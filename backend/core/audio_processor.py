import os
import tempfile
from pathlib import Path
from typing import Tuple
import librosa
import soundfile as sf
from pydub import AudioSegment
from fastapi import UploadFile, HTTPException
import ffmpeg
import logging

logger = logging.getLogger(__name__)


class AudioProcessor:

    # 支持的视频格式
    VIDEO_EXTENSIONS = {
        "mp4", "avi", "mov", "mkv", "flv", "wmv", "webm",
        "m4v", "mpg", "mpeg", "3gp", "ts"
    }

    @staticmethod
    def validate_file(file: UploadFile, allowed_extensions: set, max_size: int) -> None:
        """Validate uploaded audio file"""
        # Check extension
        ext = Path(file.filename).suffix.lower().lstrip(".")
        if ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file format. Allowed: {', '.join(allowed_extensions)}"
            )

        # Check file size
        file.file.seek(0, 2)  # Seek to end
        size = file.file.tell()
        file.file.seek(0)  # Reset

        if size > max_size:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Max size: {max_size / (1024*1024):.1f}MB"
            )

    @staticmethod
    async def save_upload(file: UploadFile, upload_dir: str) -> str:
        """Save uploaded file to temporary location"""
        os.makedirs(upload_dir, exist_ok=True)

        # Create unique filename
        temp_file = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=Path(file.filename).suffix,
            dir=upload_dir
        )
        temp_path = temp_file.name

        # Write file
        contents = await file.read()
        temp_file.write(contents)
        temp_file.close()

        return temp_path

    @staticmethod
    def is_video_file(file_path: str) -> bool:
        """Check if file is a video format"""
        ext = Path(file_path).suffix.lower().lstrip(".")
        return ext in AudioProcessor.VIDEO_EXTENSIONS

    @staticmethod
    def extract_audio_from_video(video_path: str) -> str:
        """
        Extract audio from video file using ffmpeg with VFR PTS correction.

        使用 VFR PTS 方案解决可变帧率视频的时间轴偏移问题：
        1. -fflags +genpts: 重新生成 PTS 时间戳
        2. -async 1: 音频同步，自动插入静音或丢弃采样以匹配时间戳
        3. -af aresample=async=1: 音频重采样时保持时间同步
        """
        output_path = video_path.rsplit('.', 1)[0] + '_audio.wav'

        try:
            logger.info(f"Extracting audio from video (VFR PTS mode): {video_path}")

            # 使用 subprocess 直接调用 ffmpeg 以获得更精细的控制
            import subprocess

            cmd = [
                'ffmpeg',
                '-fflags', '+genpts',           # 重新生成 PTS 时间戳
                '-i', video_path,
                '-vn',                          # 不处理视频
                '-acodec', 'pcm_s16le',         # WAV 格式
                '-ac', '1',                     # 单声道
                '-ar', '16000',                 # 16kHz 采样率
                '-af', 'aresample=async=1:first_pts=0',  # 音频重采样，同步时间戳，从0开始
                '-y',                           # 覆盖输出文件
                output_path
            ]

            logger.info(f"FFmpeg command: {' '.join(cmd)}")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True
            )

            if result.returncode != 0:
                logger.error(f"FFmpeg stderr: {result.stderr}")
                raise Exception(f"FFmpeg failed: {result.stderr}")

            logger.info(f"Audio extracted successfully with VFR correction: {output_path}")
            return output_path

        except FileNotFoundError:
            logger.error("FFmpeg not found, falling back to ffmpeg-python")
            # 回退到 ffmpeg-python 库（不带 VFR 修正）
            try:
                stream = ffmpeg.input(video_path)
                stream = ffmpeg.output(
                    stream,
                    output_path,
                    acodec='pcm_s16le',
                    ac=1,
                    ar='16000'
                )
                ffmpeg.run(stream, overwrite_output=True, capture_stdout=True, capture_stderr=True)
                logger.warning("Extracted audio without VFR correction (ffmpeg CLI not available)")
                return output_path
            except ffmpeg.Error as e:
                error_message = e.stderr.decode() if e.stderr else str(e)
                raise HTTPException(status_code=400, detail=f"Failed to extract audio: {error_message}")

        except Exception as e:
            logger.error(f"Video processing error: {str(e)}")
            raise HTTPException(
                status_code=400,
                detail=f"Failed to process video: {str(e)}"
            )

    @staticmethod
    def convert_to_wav(input_path: str) -> str:
        """Convert audio/video to WAV format for processing"""
        if input_path.lower().endswith('.wav'):
            return input_path

        # Check if it's a video file
        if AudioProcessor.is_video_file(input_path):
            logger.info(f"Detected video file, extracting audio...")
            return AudioProcessor.extract_audio_from_video(input_path)

        # Audio file conversion
        output_path = input_path.rsplit('.', 1)[0] + '_converted.wav'

        try:
            # Load with librosa and save as WAV
            audio, sr = librosa.load(input_path, sr=16000, mono=True)
            sf.write(output_path, audio, sr)
            return output_path
        except Exception as e:
            # Fallback to pydub
            try:
                audio = AudioSegment.from_file(input_path)
                audio = audio.set_frame_rate(16000).set_channels(1)
                audio.export(output_path, format='wav')
                return output_path
            except Exception as e2:
                raise HTTPException(
                    status_code=400,
                    detail=f"Failed to convert audio: {str(e2)}"
                )

    @staticmethod
    def get_audio_duration(audio_path: str) -> float:
        """Get audio duration in seconds"""
        try:
            audio, sr = librosa.load(audio_path, sr=None)
            return float(librosa.get_duration(y=audio, sr=sr))
        except Exception as e:
            return 0.0

    @staticmethod
    def cleanup(file_path: str) -> None:
        """Remove temporary file"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception:
            pass
