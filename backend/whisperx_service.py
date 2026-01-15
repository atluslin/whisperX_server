import whisperx
import torch
from typing import Optional, Dict, List
import asyncio
from concurrent.futures import ThreadPoolExecutor
import logging
import os

# 禁止 HuggingFace 自动下载
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

# 禁用 PyTorch weights_only 加载限制
os.environ["TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"] = "1"

# 禁用 transformers 的 torch 版本检查和安全警告
os.environ["TRANSFORMERS_NO_ADVISORY_WARNINGS"] = "1"

logger = logging.getLogger(__name__)


class WhisperXService:
    def __init__(self, device: str = "cuda", compute_type: str = "float16", model_dir: str = "models"):
        """
        Initialize WhisperX service with model caching

        Args:
            device: "cuda" or "cpu"
            compute_type: "float16", "int8", "float32"
            model_dir: Directory where models are stored locally
        """
        self.device = device if torch.cuda.is_available() else "cpu"
        self.compute_type = compute_type if self.device == "cuda" else "int8"
        self.model_dir = os.path.abspath(model_dir)
        self.models = {}  # Cache loaded models
        self.align_models = {}  # Cache alignment models
        self.diarize_model = None
        self.executor = ThreadPoolExecutor(max_workers=2)

        # Create model directory if it doesn't exist
        os.makedirs(self.model_dir, exist_ok=True)

        logger.info(f"WhisperX service initialized with device={self.device}, compute_type={self.compute_type}, model_dir={self.model_dir}")

    async def load_model(self, model_name: str) -> None:
        """Load and cache WhisperX model from local directory (CTranslate2 format)"""
        if model_name not in self.models:
            logger.info(f"Loading WhisperX model: {model_name} from {self.model_dir}")

            # 严格检查本地模型是否存在 (CTranslate2 格式)
            model_path = os.path.join(self.model_dir, model_name)
            if not os.path.exists(model_path):
                available_models = [d for d in os.listdir(self.model_dir)
                                   if os.path.isdir(os.path.join(self.model_dir, d))
                                   and not d.startswith('.') and d != 'align']
                raise FileNotFoundError(
                    f"Model '{model_name}' not found in {self.model_dir}.\n"
                    f"Available models: {', '.join(available_models) if available_models else 'None'}\n"
                    f"Expected path: {model_path}\n"
                    f"Note: WhisperX requires CTranslate2 format models.\n"
                    f"See models/README.md for download instructions."
                )

            # 检查 CTranslate2 模型文件
            model_bin = os.path.join(model_path, "model.bin")
            if not os.path.exists(model_bin):
                raise FileNotFoundError(
                    f"CTranslate2 model file not found: {model_bin}\n"
                    f"WhisperX requires CTranslate2 format models with:\n"
                    f"  - model.bin (required)\n"
                    f"  - config.json (required)\n"
                    f"  - vocabulary.txt or vocabulary.json (required)\n"
                    f"Download from: https://huggingface.co/Systran/faster-whisper-{model_name}"
                )

            logger.info(f"CTranslate2 model found at: {model_path}")

            loop = asyncio.get_event_loop()
            try:
                # 直接传递本地模型路径，禁止下载
                # whisperx.load_model 会自动识别本地路径
                model = await loop.run_in_executor(
                    self.executor,
                    lambda: whisperx.load_model(
                        model_path,  # 传递完整路径而不是模型名称
                        self.device,
                        compute_type=self.compute_type,
                        download_root=None  # 禁止使用下载根目录
                    )
                )
                self.models[model_name] = model
                logger.info(f"Model {model_name} loaded successfully from {model_path}")
            except Exception as e:
                logger.error(f"Failed to load model {model_name}: {e}")
                raise RuntimeError(
                    f"Failed to load CTranslate2 model '{model_name}' from {model_path}.\n"
                    f"Error: {e}\n\n"
                    f"Troubleshooting:\n"
                    f"1. Ensure you have CTranslate2 format model (not PyTorch .pt)\n"
                    f"2. Check model.bin exists in: {model_path}\n"
                    f"3. Download from: https://huggingface.co/Systran/faster-whisper-{model_name}\n"
                    f"4. Model directory should contain: model.bin, config.json, vocabulary.txt"
                )

    async def transcribe(
        self,
        audio_path: str,
        model_name: str = "large-v2",
        language: str = None,
        batch_size: int = 16,
        **kwargs
    ) -> Dict:
        """
        Step 1: Transcribe audio with WhisperX

        Returns:
            Dict with segments containing approximate timestamps
        """
        await self.load_model(model_name)
        model = self.models[model_name]

        logger.info(f"Transcribing audio: {audio_path} with model {model_name}")
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            self.executor,
            lambda: model.transcribe(
                audio_path,
                batch_size=batch_size,
                language=language
            )
        )
        logger.info(f"Transcription complete, detected language: {result.get('language')}")
        return result

    async def align_segments(
        self,
        segments: List[Dict],
        audio_path: str,
        language: str
    ) -> Dict:
        """
        Step 2: Align whisper output to get accurate word-level timestamps

        Uses Wav2Vec2 alignment model for precise word timing (禁止下载)
        """
        if language not in self.align_models:
            logger.info(f"Loading alignment model for language: {language} from {self.model_dir}")

            # Set model cache directory for alignment models
            align_model_dir = os.path.join(self.model_dir, "align")
            lang_model_dir = os.path.join(align_model_dir, language)

            # 严格检查对齐模型是否存在
            if not os.path.exists(lang_model_dir):
                available_langs = [d for d in os.listdir(align_model_dir)
                                  if os.path.isdir(os.path.join(align_model_dir, d))
                                  and not d.startswith('.')]
                raise FileNotFoundError(
                    f"Alignment model for language '{language}' not found in {align_model_dir}.\n"
                    f"Available languages: {', '.join(available_langs) if available_langs else 'None'}\n"
                    f"Please download the alignment model to: {lang_model_dir}\n"
                    f"See models/ALIGN_MODELS_GUIDE.md for instructions.\n"
                    f"Or disable word_timestamps to skip alignment."
                )

            logger.info(f"Alignment model directory found at: {lang_model_dir}")

            loop = asyncio.get_event_loop()
            try:
                # 尝试使用 whisperx 原生加载方式（设置本地路径）
                def load_align_model_native():
                    """使用 whisperx 原生方式加载对齐模型"""
                    logger.info(f"Loading alignment model for {language} from: {lang_model_dir}")

                    try:
                        # 方法1：尝试使用 whisperx.load_align_model 配置本地目录
                        import whisperx
                        model, metadata = whisperx.load_align_model(
                            language_code=language,
                            device=self.device,
                            model_dir=align_model_dir  # 传递 align 目录作为模型目录
                        )
                        logger.info(f"Loaded alignment model via whisperx.load_align_model")
                        return (model, metadata)
                    except Exception as e:
                        logger.warning(f"whisperx.load_align_model failed: {e}, trying manual load")

                    # 方法2：手动加载并构建符合 whisperx 格式的结构
                    from transformers import Wav2Vec2Processor, Wav2Vec2ForCTC
                    import torch

                    processor = Wav2Vec2Processor.from_pretrained(
                        lang_model_dir,
                        local_files_only=True
                    )
                    model = Wav2Vec2ForCTC.from_pretrained(
                        lang_model_dir,
                        local_files_only=True
                    ).to(self.device)

                    # 构建 whisperx 期望的 metadata 格式
                    tokenizer = processor.tokenizer
                    vocab_dict = tokenizer.get_vocab()

                    # whisperx.align 期望的 metadata 格式
                    metadata = {
                        "dictionary": vocab_dict,  # whisperx 期望 "dictionary" 字段
                        "language": language,
                        "sample_rate": 16000,  # whisperx 期望 "sample_rate" 非 "sampling_rate"
                        "type": "hubert",  # 标记为 hubert 类型（whisperx 支持）
                    }

                    logger.info(f"Loaded alignment model manually with vocab size: {len(vocab_dict)}")
                    return (model, metadata)

                model_metadata = await loop.run_in_executor(
                    self.executor,
                    load_align_model_native
                )
                self.align_models[language] = model_metadata
                logger.info(f"Alignment model for {language} loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load alignment model for {language}: {e}")
                logger.error("Word-level timestamps require a valid alignment model.")
                logger.error(f"Expected model location: {lang_model_dir}")
                logger.error("You can disable word_timestamps to skip alignment.")
                raise RuntimeError(
                    f"Failed to load alignment model for '{language}' from {lang_model_dir}.\n"
                    f"Error: {e}\n\n"
                    f"Solutions:\n"
                    f"1. Check model files exist in: {lang_model_dir}\n"
                    f"2. Ensure files include: config.json, model.safetensors or pytorch_model.bin\n"
                    f"3. Or disable word_timestamps to skip alignment\n"
                    f"4. Run 'python verify_align_models.py' to diagnose"
                )

        model, metadata = self.align_models[language]

        logger.info(f"Aligning segments for word-level timestamps (metadata type: {metadata.get('type', 'unknown')})")
        loop = asyncio.get_event_loop()

        try:
            # 尝试使用 whisperx.align
            result = await loop.run_in_executor(
                self.executor,
                lambda: whisperx.align(
                    segments,
                    model,
                    metadata,
                    audio_path,
                    self.device,
                    return_char_alignments=False
                )
            )
            logger.info(f"Alignment complete, got {len(result.get('word_segments', []))} word segments")
            return result
        except Exception as e:
            # whisperx.align 失败
            logger.warning(f"Alignment with whisperx failed: {e}")
            logger.warning("Word-level timestamps will not be available. Check alignment model installation.")

            # 尝试从原始 segments 中提取 words（如果存在）
            word_segments = []
            for seg in segments:
                if "words" in seg:
                    word_segments.extend(seg["words"])

            return {"segments": segments, "word_segments": word_segments}

    async def diarize(
        self,
        audio_path: str,
        min_speakers: int = None,
        max_speakers: int = None,
        hf_token: str = None
    ) -> Dict:
        """
        Step 3: Perform speaker diarization using pyannote.audio

        Requires HuggingFace token with access to pyannote models
        """
        if self.diarize_model is None:
            if not hf_token:
                raise ValueError("HuggingFace token required for diarization")

            logger.info("Loading diarization model")
            loop = asyncio.get_event_loop()
            self.diarize_model = await loop.run_in_executor(
                self.executor,
                lambda: whisperx.DiarizationPipeline(
                    use_auth_token=hf_token,
                    device=self.device
                )
            )
            logger.info("Diarization model loaded")

        logger.info(f"Performing speaker diarization (min={min_speakers}, max={max_speakers})")
        loop = asyncio.get_event_loop()
        diarize_segments = await loop.run_in_executor(
            self.executor,
            lambda: self.diarize_model(
                audio_path,
                min_speakers=min_speakers,
                max_speakers=max_speakers
            )
        )
        logger.info("Diarization complete")
        return diarize_segments

    async def assign_speakers(
        self,
        diarize_segments: Dict,
        aligned_segments: Dict
    ) -> Dict:
        """
        Step 4: Assign speaker labels to words/segments
        """
        logger.info("Assigning speakers to segments")
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            self.executor,
            lambda: whisperx.assign_word_speakers(
                diarize_segments,
                aligned_segments
            )
        )
        logger.info("Speaker assignment complete")
        return result

    async def process_audio(
        self,
        audio_path: str,
        model_name: str = "large-v2",
        language: str = None,
        enable_word_timestamps: bool = False,
        enable_diarization: bool = False,
        min_speakers: int = None,
        max_speakers: int = None,
        batch_size: int = 16,
        hf_token: str = None
    ) -> Dict:
        """
        Complete WhisperX pipeline:
        1. Transcribe audio
        2. Optional: Align for word-level timestamps (requires HuggingFace download)
        3. Optional: Diarization
        4. Optional: Assign speakers to words
        """
        # Step 1: Transcribe
        result = await self.transcribe(
            audio_path,
            model_name=model_name,
            language=language,
            batch_size=batch_size
        )

        detected_language = result.get("language", language or "en")
        segments = result["segments"]

        # Initialize result with basic segments
        aligned_result = {"segments": segments}

        # Step 2: Align for word-level timestamps (optional, requires HuggingFace download)
        # Only perform alignment if explicitly requested OR if diarization is enabled (diarization needs alignment)
        if enable_word_timestamps or enable_diarization:
            try:
                logger.info("Performing alignment for word-level timestamps...")
                aligned_result = await self.align_segments(
                    segments,
                    audio_path,
                    detected_language
                )
            except Exception as e:
                logger.warning(f"Alignment failed: {e}, using original segments")
                if enable_diarization:
                    # If diarization is requested but alignment fails, warn user
                    logger.error("Diarization requires alignment, but alignment failed. Skipping diarization.")
                    enable_diarization = False
                aligned_result = {"segments": segments}

        # Step 3 & 4: Optional diarization
        if enable_diarization and hf_token:
            try:
                diarize_segments = await self.diarize(
                    audio_path,
                    min_speakers=min_speakers,
                    max_speakers=max_speakers,
                    hf_token=hf_token
                )

                aligned_result = await self.assign_speakers(
                    diarize_segments,
                    aligned_result
                )
            except Exception as e:
                logger.error(f"Diarization failed: {e}")
                # Continue without diarization

        return {
            "language": detected_language,
            "segments": aligned_result.get("segments", []),
            "word_segments": aligned_result.get("word_segments", [])
        }
