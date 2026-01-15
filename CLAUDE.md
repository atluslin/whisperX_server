# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

WhisperX API Service is an OpenAI-compatible audio transcription API built with FastAPI and WhisperX. It provides advanced features including word-level timestamps and speaker diarization beyond the standard OpenAI Whisper API.

## Commands

### Development

```bash
# Start development server (with auto-reload)
python -m backend.main

# Or using uvicorn directly
uvicorn backend.main:app --reload --port 8000

# Start production server
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --workers 2
```

### Testing

```bash
# Run all tests
pytest backend/tests/ -v

# Run specific test file
pytest backend/tests/test_api.py -v

# Test with coverage
pytest --cov=backend backend/tests/
```

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Install PyTorch with CUDA support (GPU)
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118

# Install PyTorch CPU-only
pip install torch torchaudio

# Install WhisperX from GitHub
pip install git+https://github.com/m-bain/whisperx.git

# Download models (REQUIRED - service loads from local directory)
python download_models.py

# Or download specific model
python download_models.py --model large-v2
```

### API Testing

```bash
# Test transcription endpoint
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@test_audio.mp3" \
  -F "model=large-v2" \
  -F "response_format=verbose_json"

# Check API health
curl http://localhost:8000/health

# List available models
curl http://localhost:8000/v1/models
```

## Architecture

### Backend Structure

The backend follows a layered architecture:

1. **API Layer** (`backend/api/v1/audio.py`)
   - FastAPI endpoints implementing OpenAI-compatible interface
   - Handles HTTP requests, form data parsing, and response formatting
   - Supports multiple output formats (JSON, text, SRT, VTT)

2. **Service Layer** (`backend/whisperx_service.py`)
   - Core WhisperX integration with 4-step pipeline:
     - Step 1: Transcribe audio with Whisper
     - Step 2: Align segments for word-level timestamps (Wav2Vec2)
     - Step 3: Diarization to identify speakers (pyannote.audio)
     - Step 4: Assign speakers to words/segments
   - Model caching to avoid reloading (10-30 second startup time)
   - Async wrapper around CPU/GPU-bound operations using ThreadPoolExecutor

3. **Core Utilities** (`backend/core/`)
   - `audio_processor.py`: File validation, format conversion, duration calculation
   - Audio conversion to WAV format for WhisperX compatibility

4. **Configuration** (`backend/config.py`)
   - Pydantic settings for environment variables
   - Device configuration (CUDA/CPU)
   - Model paths and caching

5. **Data Models** (`backend/models.py`)
   - Pydantic models for request validation
   - Response serialization with OpenAI compatibility

### WhisperX Pipeline Flow

```
Audio File Upload
    ↓
File Validation & Conversion to WAV
    ↓
WhisperX Transcription (approximate timestamps)
    ↓
Wav2Vec2 Alignment (word-level timestamps)
    ↓
[Optional] Pyannote Diarization (speaker identification)
    ↓
[Optional] Speaker Assignment to words
    ↓
Format Response (JSON/SRT/VTT/Text)
    ↓
Return to Client
```

### Async Strategy

- FastAPI endpoints are `async def` for non-blocking I/O
- WhisperX operations (CPU/GPU-bound) run in ThreadPoolExecutor
- This allows handling multiple requests while one is processing
- Model loading is lazy and cached to minimize startup time

### Frontend Architecture

Simple single-page application (no framework):
- `index.html`: Structure and UI components
- `styles.css`: Gradient design with responsive layout
- `app.js`: Vanilla JavaScript for API calls and result rendering

## Key Design Patterns

### Local Model Loading

Service loads models from local `models/` directory:
```python
# backend/whisperx_service.py
def __init__(self, device, compute_type, model_dir="models"):
    self.model_dir = os.path.abspath(model_dir)
    # ...

async def load_model(self, model_name):
    # Check if model exists locally before loading
    model_path = os.path.join(self.model_dir, model_name)
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model '{model_name}' not found...")

    # Load with download_root pointing to local directory
    model = whisperx.load_model(
        model_name,
        self.device,
        compute_type=self.compute_type,
        download_root=self.model_dir
    )
```

**Key points:**
- Models are NOT auto-downloaded at runtime
- User must download models first using `download_models.py`
- Service verifies model exists before loading
- WhisperX's `download_root` parameter points to local directory
- Alignment models cached in `models/align/` subdirectory

### Model Caching

Models are cached in memory on first use:
```python
# backend/whisperx_service.py
self.models = {}  # Cache Whisper models
self.align_models = {}  # Cache alignment models per language
self.diarize_model = None  # Single diarization model
```

This avoids 10-30 second reload time on subsequent requests.

### OpenAI Compatibility

The API matches OpenAI's `/v1/audio/transcriptions` endpoint:
- Same required parameters (file, model)
- Same optional parameters (language, prompt, response_format, temperature)
- Extended with WhisperX-specific parameters (enable_diarization, word_timestamps, etc.)

### Error Handling

- File validation at upload (size, format)
- Graceful degradation (continue without diarization if it fails)
- Cleanup of temporary files in finally blocks
- HTTP exceptions with appropriate status codes

## Configuration

### Environment Variables

Critical settings in `.env`:
- `WHISPERX_DEVICE`: "cuda" or "cpu" - auto-detects if CUDA unavailable
- `WHISPERX_COMPUTE_TYPE`: "float16" (GPU) or "int8" (CPU)
- `ENABLE_DIARIZATION`: Requires HuggingFace token
- `HF_TOKEN`: For pyannote.audio models (speaker diarization)

### Model Selection

Available models with trade-offs:
- `large-v3`, `large-v2`: Best accuracy, ~10GB GPU memory
- `medium`: Good balance, ~5GB GPU memory
- `small`: Fast, ~2GB GPU memory
- `base`: Fastest, ~1GB GPU memory

## Common Issues

### Model Not Found
- Service requires models in local `models/` directory
- Models are NOT auto-downloaded
- Run `python download_models.py` to download models
- See `models/README.md` for manual download instructions
- Verify model exists: check `models/large-v2/` directory has files
- Error message: "Model 'large-v2' not found in models"

### Model Directory Configuration
- Default model directory: `models/` in project root
- Change via `MODEL_CACHE_DIR` in `.env`
- Must be absolute path or relative to project root
- Service creates directory on startup if missing
- Models structure: `models/large-v2/`, `models/medium/`, etc.
- Alignment models cached in: `models/align/`

### FFmpeg Not Found
- WhisperX requires FFmpeg for audio processing
- Must be installed system-wide and in PATH
- Used by `audio_processor.py` for format conversion

### CUDA Out of Memory
- Reduce `WHISPERX_BATCH_SIZE` in `.env`
- Use smaller model (medium, small, base)
- Switch to `int8` compute type
- Check no other processes using GPU

### Diarization Fails
- Requires HuggingFace token with pyannote access
- Must accept model terms at huggingface.co/pyannote/speaker-diarization-3.1
- Set `ENABLE_DIARIZATION=True` and valid `HF_TOKEN` in `.env`

### Alignment Fails for Language
- WhisperX alignment requires language-specific models
- Not all languages have alignment models available
- Falls back to original timestamps if alignment fails

## Development Guidelines

### Adding New Endpoints

1. Create route in `backend/api/v1/` directory
2. Import and include router in `backend/main.py`
3. Use existing services (WhisperXService, AudioProcessor)
4. Follow async pattern with ThreadPoolExecutor for CPU-bound work

### Modifying WhisperX Pipeline

Core logic in `whisperx_service.py`:
- `transcribe()`: Step 1 - initial transcription
- `align_segments()`: Step 2 - word timestamps
- `diarize()`: Step 3 - speaker detection
- `assign_speakers()`: Step 4 - assign speakers to words

Each step is async and can be modified independently.

### Response Format Changes

Format converters in `backend/api/v1/audio.py`:
- `format_srt()`: Convert to SubRip format
- `format_vtt()`: Convert to WebVTT format
- Timestamp helpers: `format_timestamp_srt()`, `format_timestamp_vtt()`

### Frontend Modifications

No build step required - edit HTML/CSS/JS directly:
- `frontend/index.html`: Structure
- `frontend/static/css/styles.css`: Styling
- `frontend/static/js/app.js`: API calls and rendering

## File Locations

### Critical Backend Files
- `backend/main.py:58-75` - CORS and directory setup
- `backend/whisperx_service.py:50-77` - Core transcription pipeline
- `backend/api/v1/audio.py:79-175` - Main transcription endpoint
- `backend/core/audio_processor.py:34-51` - Audio conversion logic

### Frontend Entry Points
- `frontend/static/js/app.js:45-118` - Main transcription handler
- `frontend/static/js/app.js:230-260` - Segment rendering
- `frontend/index.html:89-132` - Configuration UI

## Performance Optimization

### GPU Usage
- Set `WHISPERX_DEVICE=cuda` and `WHISPERX_COMPUTE_TYPE=float16`
- Expect ~70x realtime speed with large-v2 on modern GPU
- Monitor GPU memory with `nvidia-smi`

### CPU Usage
- Set `WHISPERX_DEVICE=cpu` and `WHISPERX_COMPUTE_TYPE=int8`
- Consider smaller models (medium, small, base)
- Expect ~1-5x realtime speed depending on model

### Batch Size Tuning
- Higher batch_size = faster processing but more memory
- Default 16 is balanced for most GPUs
- Reduce to 8 or 4 if OOM errors occur
- Increase to 32 if GPU underutilized

## Testing Strategy

Add test audio files to `backend/tests/fixtures/`:
- Short samples (5-10 seconds) for unit tests
- Multi-speaker samples for diarization tests
- Multiple languages for language detection tests

Mock WhisperX service in tests to avoid model loading:
```python
@pytest.fixture
def mock_whisperx(monkeypatch):
    # Mock the service to return fake results
    pass
```
