from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import PlainTextResponse, JSONResponse
from typing import Optional
import logging
import re

from backend.models import ResponseFormat
from backend.whisperx_service import WhisperXService
from backend.core.audio_processor import AudioProcessor
from backend.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

# 尝试导入 opencc（繁简转换）
try:
    from opencc import OpenCC
    OPENCC_AVAILABLE = True
    t2s_converter = OpenCC('t2s')  # 繁体到简体
    logger.info("OpenCC loaded successfully - Traditional to Simplified Chinese conversion enabled")
except ImportError:
    OPENCC_AVAILABLE = False
    t2s_converter = None
    logger.warning("opencc-python-reimplemented not installed. Install with: pip install opencc-python-reimplemented")

# Initialize services
whisperx_service = WhisperXService(
    device=settings.WHISPERX_DEVICE,
    compute_type=settings.WHISPERX_COMPUTE_TYPE,
    model_dir=settings.MODEL_CACHE_DIR
)
audio_processor = AudioProcessor()


def format_srt(segments: list) -> str:
    """Convert segments to SRT format"""
    srt_output = []
    for i, seg in enumerate(segments, 1):
        start = format_timestamp_srt(seg['start'])
        end = format_timestamp_srt(seg['end'])
        text = seg['text'].strip()
        srt_output.append(f"{i}\n{start} --> {end}\n{text}\n")
    return "\n".join(srt_output)


def format_timestamp_srt(seconds: float) -> str:
    """Format timestamp for SRT (HH:MM:SS,mmm)"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def format_vtt(segments: list) -> str:
    """Convert segments to WebVTT format"""
    vtt_output = ["WEBVTT\n"]
    for seg in segments:
        start = format_timestamp_vtt(seg['start'])
        end = format_timestamp_vtt(seg['end'])
        text = seg['text'].strip()
        vtt_output.append(f"{start} --> {end}\n{text}\n")
    return "\n".join(vtt_output)


def format_timestamp_vtt(seconds: float) -> str:
    """Format timestamp for VTT (HH:MM:SS.mmm)"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"


def add_punctuation_simple(text: str, language: str = "zh") -> str:
    """
    简单的标点恢复（基于规则）
    改进：基于标点密度判断，而不是简单检查是否存在标点

    Args:
        text: 无标点或缺少标点的文本
        language: 语言代码

    Returns:
        添加了标点的文本
    """
    if not text or not text.strip():
        return text

    text = text.strip()

    # 定义标点符号
    cn_puncts = '，。！？；：、'
    en_puncts = ',.!?;:'
    all_puncts = cn_puncts + en_puncts

    # 计算标点密度：每多少字符有一个标点
    punct_count = sum(1 for c in text if c in all_puncts)
    text_len = len(text)

    # 如果标点密度足够（中文每20字符至少1个标点，英文每40字符至少1个标点），跳过
    if language in ["zh", "zh-CN", "zh-TW", "chinese"]:
        min_density = 20  # 中文每20字符应有1个标点
    else:
        min_density = 40  # 英文每40字符应有1个标点

    if punct_count > 0 and text_len / punct_count <= min_density:
        logger.debug(f"Punctuation density sufficient ({text_len}/{punct_count}={text_len/punct_count:.1f}), skipping")
        return text

    logger.debug(f"Adding punctuation, current density: {text_len}/{punct_count if punct_count else 'none'}")

    if language in ["zh", "zh-CN", "zh-TW", "chinese"]:
        # 中文：直接处理字符
        result = []
        chars = list(text)
        current_len = 0

        for i, char in enumerate(chars):
            result.append(char)

            # 如果当前字符是标点，重置计数
            if char in all_puncts:
                current_len = 0
                continue

            current_len += 1

            # 每 15-20 字符，在常见虚词后添加逗号
            if current_len >= 15 and char in '的了是在有和与对从向把被让给':
                if i < len(chars) - 3:  # 不在末尾
                    result.append('，')
                    current_len = 0
            # 如果超过25字符还没标点，强制添加
            elif current_len >= 25 and i < len(chars) - 3:
                result.append('，')
                current_len = 0

        # 末尾添加句号（如果没有）
        if result and result[-1] not in '。！？，；：':
            result.append('。')

        return ''.join(result)
    else:
        # 英文：基于词处理
        words = text.split()
        result = []
        word_count = 0

        for i, word in enumerate(words):
            result.append(word)

            # 如果词末尾有标点，重置计数
            if word and word[-1] in all_puncts:
                word_count = 0
                continue

            word_count += 1

            # 每8个词添加逗号
            if word_count >= 8 and i < len(words) - 2:
                result[-1] = result[-1] + ','
                word_count = 0

        text = ' '.join(result)
        if text and text[-1] not in '.!?,;:':
            text += '.'

        return text


def convert_to_simplified(text: str) -> str:
    """繁体转简体"""
    if not text:
        return text
    if not OPENCC_AVAILABLE:
        logger.warning("OpenCC not available, skipping Traditional->Simplified conversion")
        return text
    try:
        result = t2s_converter.convert(text)
        if result != text:
            logger.debug(f"Converted: '{text[:30]}...' -> '{result[:30]}...'")
        return result
    except Exception as e:
        logger.error(f"OpenCC conversion failed: {e}")
        return text


def resegment_by_length(segments: list, max_chars: int) -> list:
    """
    按字符长度重新分段：
    1. 先合并所有段落文本
    2. 在目标长度附近寻找最近的标点符号断句

    Args:
        segments: 原始 segments
        max_chars: 目标断句长度（会在附近寻找最佳断点）

    Returns:
        重新分段后的 segments
    """
    if max_chars <= 0:
        logger.warning(f"Invalid max_chars: {max_chars}, skipping resegmentation")
        return segments

    if not segments:
        return segments

    # 标点符号定义（按优先级）
    # 句末标点 - 最佳断点
    end_puncts = '。！？.!?'
    # 句中标点 - 次佳断点
    mid_puncts = '，；：、,;:'
    # 搜索范围：目标位置 ±40%
    search_range = int(max_chars * 0.4)

    # 第一步：合并所有 segments 的文本，保留时间信息
    total_text = ""
    char_to_time = []  # 每个字符对应的时间

    for seg in segments:
        text = seg.get('text', '').strip()
        if not text:
            continue

        start_time = seg['start']
        end_time = seg['end']
        duration = end_time - start_time

        # 计算每个字符的时间
        for i, char in enumerate(text):
            char_time = start_time + duration * (i / len(text)) if len(text) > 0 else start_time
            char_to_time.append(char_time)
            total_text += char

    if not total_text:
        return segments

    logger.info(f"Resegmenting: total_chars={len(total_text)}, target_length={max_chars}, search_range=±{search_range}")

    def find_nearest_punct(text: str, target_pos: int, search_range: int, punct_chars: str) -> int:
        """在目标位置附近寻找最近的标点符号"""
        best_pos = -1
        min_distance = float('inf')

        # 搜索范围：[target_pos - search_range, target_pos + search_range]
        start = max(0, target_pos - search_range)
        end = min(len(text), target_pos + search_range)

        for i in range(start, end):
            if text[i] in punct_chars:
                distance = abs(i - target_pos)
                if distance < min_distance:
                    min_distance = distance
                    best_pos = i

        return best_pos

    # 第二步：按目标长度分割，在附近寻找最佳断点
    new_segments = []
    current_pos = 0

    while current_pos < len(total_text):
        # 目标结束位置
        target_pos = current_pos + max_chars

        if target_pos >= len(total_text):
            # 最后一段，直接取到末尾
            end_pos = len(total_text)
        else:
            # 在目标位置附近寻找最佳断点
            end_pos = -1

            # 优先找句末标点（。！？.!?）
            punct_pos = find_nearest_punct(total_text, target_pos, search_range, end_puncts)
            if punct_pos > current_pos:
                end_pos = punct_pos + 1  # 包含标点

            # 其次找句中标点（，；：、,;:）
            if end_pos <= current_pos:
                punct_pos = find_nearest_punct(total_text, target_pos, search_range, mid_puncts)
                if punct_pos > current_pos:
                    end_pos = punct_pos + 1

            # 再找空格（英文）
            if end_pos <= current_pos:
                punct_pos = find_nearest_punct(total_text, target_pos, search_range, ' ')
                if punct_pos > current_pos:
                    end_pos = punct_pos + 1

            # 都没找到，使用目标位置
            if end_pos <= current_pos:
                end_pos = min(target_pos, len(total_text))

        # 防止无限循环
        if end_pos <= current_pos:
            end_pos = min(current_pos + max_chars, len(total_text))

        # 提取这一段
        segment_text = total_text[current_pos:end_pos].strip()
        if segment_text:
            # 计算时间戳
            segment_start = char_to_time[current_pos] if current_pos < len(char_to_time) else 0
            segment_end = char_to_time[min(end_pos - 1, len(char_to_time) - 1)] if char_to_time else 0
            # 确保结束时间大于开始时间
            if segment_end <= segment_start:
                segment_end = segment_start + 0.5

            new_seg = {
                'start': segment_start,
                'end': segment_end,
                'text': segment_text
            }
            new_segments.append(new_seg)

        current_pos = end_pos

    logger.info(f"Resegmented into {len(new_segments)} segments (was {len(segments)})")
    return new_segments


@router.post("/transcriptions")
async def create_transcription(
    file: UploadFile = File(...),
    model: str = Form("large-v2"),
    language: Optional[str] = Form(None),
    prompt: Optional[str] = Form(None),
    response_format: str = Form("json"),
    temperature: float = Form(0.0),
    enable_diarization: bool = Form(False),
    min_speakers: Optional[int] = Form(None),
    max_speakers: Optional[int] = Form(None),
    word_timestamps: bool = Form(False),
    batch_size: int = Form(16),
    max_segment_length: Optional[int] = Form(25),  # 默认25字符断句
    force_simplified: bool = Form(True),
    add_punctuation: bool = Form(True),
):
    """
    Transcribe audio file (OpenAI-compatible endpoint with WhisperX extensions)

    Args:
        file: Audio file to transcribe
        model: Model name (e.g., "large-v2", "large-v3", "medium", "small", "base")
        language: ISO-639-1 language code (optional, auto-detect if not provided)
        prompt: Context to guide transcription style
        response_format: Output format (json, text, srt, vtt, verbose_json)
        temperature: Sampling temperature (0-1)
        enable_diarization: Enable speaker identification
        min_speakers: Minimum number of speakers (for diarization)
        max_speakers: Maximum number of speakers (for diarization)
        word_timestamps: Include word-level timestamps (requires HuggingFace download)
        batch_size: Batch size for processing
        max_segment_length: Maximum characters per segment (for smart line breaking)
        force_simplified: Convert traditional Chinese to simplified (default: True)
        add_punctuation: Auto-add punctuation if missing (default: True)

    Returns:
        Transcription in requested format
    """
    temp_path = None
    converted_path = None

    try:
        # Validate file
        audio_processor.validate_file(
            file,
            settings.ALLOWED_EXTENSIONS,
            settings.MAX_FILE_SIZE
        )

        # Save uploaded file
        temp_path = await audio_processor.save_upload(file, settings.UPLOAD_DIR)
        logger.info(f"Processing file: {file.filename}")

        # Convert to WAV if needed
        converted_path = audio_processor.convert_to_wav(temp_path)

        # Get audio duration
        duration = audio_processor.get_audio_duration(converted_path)

        # Process with WhisperX
        result = await whisperx_service.process_audio(
            audio_path=converted_path,
            model_name=model,
            language=language,
            enable_word_timestamps=word_timestamps,
            enable_diarization=enable_diarization and settings.ENABLE_DIARIZATION,
            min_speakers=min_speakers,
            max_speakers=max_speakers,
            batch_size=batch_size,
            hf_token=settings.HF_TOKEN
        )

        segments = result["segments"]
        detected_language = result["language"]

        # 检查是否是中文
        is_chinese = detected_language in ["zh", "zh-CN", "zh-TW", "chinese", "yue", "cantonese"]
        logger.info(f"Detected language: {detected_language}, is_chinese: {is_chinese}")
        logger.info(f"Post-processing options: force_simplified={force_simplified}, add_punctuation={add_punctuation}, max_segment_length={max_segment_length}")

        # 后处理每个 segment 的文本
        processed_count = 0
        for seg in segments:
            text = seg.get("text", "").strip()
            if text:
                original_text = text

                # 1. 繁体转简体（中文，如果启用）
                if force_simplified and is_chinese:
                    text = convert_to_simplified(text)

                # 2. 添加标点符号（如果启用）
                if add_punctuation:
                    text = add_punctuation_simple(text, detected_language)

                if text != original_text:
                    processed_count += 1

                seg["text"] = text

        logger.info(f"Post-processed {processed_count}/{len(segments)} segments")

        # 3. 按字符长度重新分段（如果指定）
        if max_segment_length and max_segment_length > 0:
            original_count = len(segments)
            # 统计原始段落长度
            seg_lengths = [len(seg.get('text', '')) for seg in segments]
            long_segs = sum(1 for l in seg_lengths if l > max_segment_length)
            logger.info(f"Resegmenting: max_length={max_segment_length}, segments={original_count}, "
                       f"long_segments={long_segs}, lengths={seg_lengths[:5]}...")
            segments = resegment_by_length(segments, max_segment_length)
            new_lengths = [len(seg.get('text', '')) for seg in segments]
            logger.info(f"After resegmenting: {len(segments)} segments (was {original_count}), "
                       f"new_lengths={new_lengths[:5]}...")

        # Extract full text
        full_text = " ".join([seg.get("text", "").strip() for seg in segments])

        # Format response based on response_format
        if response_format == ResponseFormat.TEXT.value:
            return PlainTextResponse(content=full_text)

        elif response_format == ResponseFormat.SRT.value:
            srt_content = format_srt(segments)
            return PlainTextResponse(content=srt_content, media_type="text/plain")

        elif response_format == ResponseFormat.VTT.value:
            vtt_content = format_vtt(segments)
            return PlainTextResponse(content=vtt_content, media_type="text/plain")

        elif response_format == ResponseFormat.VERBOSE_JSON.value:
            # Calculate speaker statistics
            speakers = {}
            if enable_diarization:
                for seg in segments:
                    speaker = seg.get("speaker")
                    if speaker:
                        if speaker not in speakers:
                            speakers[speaker] = 0
                        speakers[speaker] += seg["end"] - seg["start"]

            speaker_list = [
                {"id": spk, "duration": dur}
                for spk, dur in speakers.items()
            ]

            return JSONResponse(content={
                "text": full_text,
                "task": "transcribe",
                "language": detected_language,
                "duration": duration,
                "segments": segments,
                "speakers": speaker_list if speaker_list else None
            })

        else:  # JSON (default)
            return JSONResponse(content={"text": full_text})

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Transcription error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Transcription failed: {str(e)}")

    finally:
        # Cleanup temporary files
        if temp_path:
            audio_processor.cleanup(temp_path)
        if converted_path and converted_path != temp_path:
            audio_processor.cleanup(converted_path)
