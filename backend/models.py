from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from enum import Enum


class ResponseFormat(str, Enum):
    JSON = "json"
    TEXT = "text"
    SRT = "srt"
    VTT = "vtt"
    VERBOSE_JSON = "verbose_json"


class TranscriptionRequest(BaseModel):
    model: str = Field(default="large-v2", description="Model name")
    language: Optional[str] = Field(None, description="ISO-639-1 language code")
    prompt: Optional[str] = Field(None, description="Context prompt")
    response_format: ResponseFormat = Field(ResponseFormat.JSON, description="Output format")
    temperature: float = Field(0.0, ge=0.0, le=1.0, description="Sampling temperature")

    # WhisperX-specific
    enable_diarization: bool = Field(False, description="Enable speaker diarization")
    min_speakers: Optional[int] = Field(None, ge=1, description="Minimum speakers")
    max_speakers: Optional[int] = Field(None, ge=1, description="Maximum speakers")
    word_timestamps: bool = Field(True, description="Include word-level timestamps")
    batch_size: int = Field(16, ge=1, le=32, description="Batch size")

    @field_validator("max_speakers")
    @classmethod
    def validate_speaker_range(cls, v, info):
        if v and "min_speakers" in info.data and info.data["min_speakers"]:
            if v < info.data["min_speakers"]:
                raise ValueError("max_speakers must be >= min_speakers")
        return v


class WordTimestamp(BaseModel):
    word: str
    start: float
    end: float
    score: float
    speaker: Optional[str] = None


class Segment(BaseModel):
    id: Optional[int] = None
    start: float
    end: float
    text: str
    words: Optional[List[WordTimestamp]] = None
    speaker: Optional[str] = None
    temperature: Optional[float] = None
    avg_logprob: Optional[float] = None
    compression_ratio: Optional[float] = None
    no_speech_prob: Optional[float] = None


class SpeakerInfo(BaseModel):
    id: str
    duration: float


class TranscriptionResponse(BaseModel):
    text: str


class VerboseTranscriptionResponse(BaseModel):
    text: str
    task: str = "transcribe"
    language: str
    duration: float
    segments: List[Segment]
    speakers: Optional[List[SpeakerInfo]] = None
