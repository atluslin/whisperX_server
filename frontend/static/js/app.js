// API Configuration
const API_BASE_URL = window.location.origin;
const API_ENDPOINT = `${API_BASE_URL}/v1/audio/transcriptions`;

// State
let currentResult = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeEventListeners();
});

function initializeEventListeners() {
    // File input
    const fileInput = document.getElementById('audioFile');
    fileInput.addEventListener('change', handleFileSelect);

    // Temperature slider
    const tempSlider = document.getElementById('temperature');
    tempSlider.addEventListener('input', (e) => {
        document.getElementById('tempValue').textContent = e.target.value;
    });

    // Diarization toggle
    const diarizationCheckbox = document.getElementById('enableDiarization');
    diarizationCheckbox.addEventListener('change', (e) => {
        const options = document.getElementById('diarizationOptions');
        options.style.display = e.target.checked ? 'block' : 'none';
    });

    // Transcribe button
    const transcribeBtn = document.getElementById('transcribeBtn');
    transcribeBtn.addEventListener('click', handleTranscribe);
}

function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        const fileName = file.name;
        const fileExt = fileName.split('.').pop().toLowerCase();
        const videoExts = ['mp4', 'avi', 'mov', 'mkv', 'flv', 'wmv', 'webm', 'm4v', 'mpg', 'mpeg', '3gp', 'ts'];

        if (videoExts.includes(fileExt)) {
            document.getElementById('fileName').textContent = fileName + ' (视频 - 将提取音频)';
        } else {
            document.getElementById('fileName').textContent = fileName;
        }
    }
}

async function handleTranscribe() {
    // Validate file
    const fileInput = document.getElementById('audioFile');
    if (!fileInput.files || fileInput.files.length === 0) {
        showError('请选择一个音频或视频文件');
        return;
    }

    // Hide previous results/errors
    hideSection('resultsSection');
    hideSection('errorSection');

    // Check if it's a video file
    const file = fileInput.files[0];
    const fileExt = file.name.split('.').pop().toLowerCase();
    const videoExts = ['mp4', 'avi', 'mov', 'mkv', 'flv', 'wmv', 'webm', 'm4v', 'mpg', 'mpeg', '3gp', 'ts'];
    const isVideo = videoExts.includes(fileExt);

    // Show progress
    showSection('progressSection');
    setProgress(0, '上传文件中...');

    // Disable button
    const btn = document.getElementById('transcribeBtn');
    btn.disabled = true;
    document.getElementById('btnText').textContent = '处理中...';
    document.getElementById('btnSpinner').style.display = 'inline-block';

    try {
        // Build form data
        const formData = new FormData();
        formData.append('file', file);
        formData.append('model', document.getElementById('model').value);

        const language = document.getElementById('language').value;
        if (language) {
            formData.append('language', language);
        }

        const prompt = document.getElementById('prompt').value;
        if (prompt) {
            formData.append('prompt', prompt);
        }

        formData.append('response_format', document.getElementById('responseFormat').value);
        formData.append('temperature', document.getElementById('temperature').value);
        formData.append('word_timestamps', document.getElementById('wordTimestamps').checked);
        formData.append('enable_diarization', document.getElementById('enableDiarization').checked);

        const minSpeakers = document.getElementById('minSpeakers').value;
        if (minSpeakers) {
            formData.append('min_speakers', minSpeakers);
        }

        const maxSpeakers = document.getElementById('maxSpeakers').value;
        if (maxSpeakers) {
            formData.append('max_speakers', maxSpeakers);
        }

        formData.append('batch_size', document.getElementById('batchSize').value);

        const maxSegmentLengthInput = document.getElementById('maxSegmentLength');
        const maxSegmentLength = maxSegmentLengthInput.value.trim();
        // 始终发送 max_segment_length，使用输入值或默认值 25
        if (maxSegmentLength && parseInt(maxSegmentLength) > 0) {
            formData.append('max_segment_length', parseInt(maxSegmentLength));
            console.log('Sending max_segment_length:', parseInt(maxSegmentLength));
        } else {
            // 使用默认值 25
            formData.append('max_segment_length', 25);
            console.log('Using default max_segment_length: 25');
        }

        formData.append('force_simplified', document.getElementById('forceSimplified').checked);
        formData.append('add_punctuation', document.getElementById('addPunctuation').checked);

        // Update progress
        if (isVideo) {
            setProgress(20, '提取视频音频中...');
            // Simulate audio extraction progress
            await new Promise(resolve => setTimeout(resolve, 1000));
            setProgress(40, '转录音频中...');
        } else {
            setProgress(30, '转录音频中...');
        }

        // Make API call
        const response = await fetch(API_ENDPOINT, {
            method: 'POST',
            body: formData
        });

        setProgress(80, '处理结果中...');

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || '转录失败');
        }

        // Handle response based on format
        const responseFormat = document.getElementById('responseFormat').value;
        let result;

        if (responseFormat === 'text' || responseFormat === 'srt' || responseFormat === 'vtt') {
            result = await response.text();
            currentResult = { text: result, format: responseFormat };
            displayTextResult(result, responseFormat);
        } else {
            result = await response.json();
            currentResult = result;
            displayJsonResult(result);
        }

        setProgress(100, '完成!');
        setTimeout(() => {
            hideSection('progressSection');
            showSection('resultsSection');
        }, 500);

    } catch (error) {
        console.error('Transcription error:', error);
        showError(error.message);
        hideSection('progressSection');
    } finally {
        // Re-enable button
        btn.disabled = false;
        document.getElementById('btnText').textContent = '开始转录';
        document.getElementById('btnSpinner').style.display = 'none';
    }
}

function displayTextResult(text, format) {
    // Display text
    document.getElementById('transcriptionText').textContent = text;

    // Hide segments and speakers
    hideSection('segmentsGroup');
    hideSection('speakersGroup');

    // Show raw response
    document.getElementById('rawJson').textContent = text;
}

function displayJsonResult(result) {
    // Display metadata if available
    if (result.language || result.duration) {
        const metadataHtml = `
            ${result.language ? `
                <div class="metadata-item">
                    <div class="metadata-label">语言</div>
                    <div class="metadata-value">${result.language.toUpperCase()}</div>
                </div>
            ` : ''}
            ${result.duration ? `
                <div class="metadata-item">
                    <div class="metadata-label">时长</div>
                    <div class="metadata-value">${formatDuration(result.duration)}</div>
                </div>
            ` : ''}
            ${result.segments ? `
                <div class="metadata-item">
                    <div class="metadata-label">分段数</div>
                    <div class="metadata-value">${result.segments.length}</div>
                </div>
            ` : ''}
        `;
        document.getElementById('metadata').innerHTML = metadataHtml;
    }

    // Display transcription text
    document.getElementById('transcriptionText').textContent = result.text || '无转录内容';

    // Display segments if available
    if (result.segments && result.segments.length > 0) {
        displaySegments(result.segments);
        showSection('segmentsGroup');
    } else {
        hideSection('segmentsGroup');
    }

    // Display speakers if available
    if (result.speakers && result.speakers.length > 0) {
        displaySpeakers(result.speakers);
        showSection('speakersGroup');
    } else {
        hideSection('speakersGroup');
    }

    // Show raw JSON
    document.getElementById('rawJson').textContent = JSON.stringify(result, null, 2);
}

function displaySegments(segments) {
    const container = document.getElementById('segments');
    container.innerHTML = '';

    segments.forEach((segment, index) => {
        const segmentDiv = document.createElement('div');
        segmentDiv.className = 'segment';

        const header = `
            <div class="segment-header">
                <span class="segment-time">
                    ${formatTimestamp(segment.start)} → ${formatTimestamp(segment.end)}
                </span>
                ${segment.speaker ? `<span class="segment-speaker">${segment.speaker}</span>` : ''}
            </div>
        `;

        const text = `<div class="segment-text">${segment.text}</div>`;

        let words = '';
        if (segment.words && segment.words.length > 0) {
            words = '<div class="segment-words">';
            segment.words.forEach(word => {
                words += `
                    <span class="word-badge">
                        <span class="word-text">${word.word}</span>
                        <span class="word-time">${formatTimestamp(word.start)}</span>
                    </span>
                `;
            });
            words += '</div>';
        }

        segmentDiv.innerHTML = header + text + words;
        container.appendChild(segmentDiv);
    });
}

function displaySpeakers(speakers) {
    const container = document.getElementById('speakers');
    container.innerHTML = '';

    speakers.forEach(speaker => {
        const speakerDiv = document.createElement('div');
        speakerDiv.className = 'speaker-card';
        speakerDiv.innerHTML = `
            <span class="speaker-id">${speaker.id}</span>
            <span class="speaker-duration">${formatDuration(speaker.duration)}</span>
        `;
        container.appendChild(speakerDiv);
    });
}

function formatTimestamp(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = (seconds % 60).toFixed(1);
    return `${mins}:${secs.padStart(4, '0')}`;
}

function formatDuration(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}分${secs}秒`;
}

function setProgress(percent, text) {
    document.getElementById('progressFill').style.width = `${percent}%`;
    document.getElementById('progressText').textContent = text;
}

function showSection(id) {
    document.getElementById(id).style.display = 'block';
}

function hideSection(id) {
    document.getElementById(id).style.display = 'none';
}

function showError(message) {
    document.getElementById('errorMessage').textContent = message;
    showSection('errorSection');
}

function copyToClipboard(elementId) {
    const element = document.getElementById(elementId);
    const text = element.textContent || element.innerText;

    // 尝试使用现代 API
    if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(() => {
            showCopySuccess('已复制到剪贴板!');
        }).catch(err => {
            console.error('复制失败:', err);
            fallbackCopy(text);
        });
    } else {
        // 回退方案：使用 execCommand
        fallbackCopy(text);
    }
}

function fallbackCopy(text) {
    const textArea = document.createElement('textarea');
    textArea.value = text;
    textArea.style.position = 'fixed';
    textArea.style.left = '-9999px';
    textArea.style.top = '-9999px';
    document.body.appendChild(textArea);
    textArea.focus();
    textArea.select();

    try {
        const successful = document.execCommand('copy');
        if (successful) {
            showCopySuccess('已复制到剪贴板!');
        } else {
            alert('复制失败，请手动复制');
        }
    } catch (err) {
        console.error('复制失败:', err);
        alert('复制失败，请手动复制');
    }

    document.body.removeChild(textArea);
}

function showCopySuccess(message) {
    // 创建提示元素
    const toast = document.createElement('div');
    toast.textContent = message;
    toast.style.cssText = `
        position: fixed;
        top: 20px;
        left: 50%;
        transform: translateX(-50%);
        background: #4CAF50;
        color: white;
        padding: 12px 24px;
        border-radius: 8px;
        z-index: 10000;
        font-size: 14px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    `;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 2000);
}

function downloadJson() {
    if (!currentResult) return;

    const dataStr = JSON.stringify(currentResult, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);

    const link = document.createElement('a');
    link.href = url;
    link.download = `transcription-${Date.now()}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
}

function downloadSrt() {
    if (!currentResult) {
        alert('没有可下载的数据');
        return;
    }

    let srtContent = '';

    // 情况1：已经是 SRT 格式
    if (currentResult.format === 'srt') {
        srtContent = currentResult.text;
    }
    // 情况2：有 segments 数据（verbose_json 格式）
    else if (currentResult.segments && currentResult.segments.length > 0) {
        currentResult.segments.forEach((seg, index) => {
            const startTime = formatSrtTime(seg.start);
            const endTime = formatSrtTime(seg.end);
            const text = seg.text.trim();

            srtContent += `${index + 1}\n`;
            srtContent += `${startTime} --> ${endTime}\n`;
            srtContent += `${text}\n\n`;
        });
    }
    // 情况3：没有可用数据
    else {
        alert('没有字幕数据。请选择"详细JSON"格式重新转录。');
        return;
    }

    const dataBlob = new Blob([srtContent], { type: 'text/plain; charset=utf-8' });
    const url = URL.createObjectURL(dataBlob);

    const link = document.createElement('a');
    link.href = url;
    link.download = `transcription-${Date.now()}.srt`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);

    showCopySuccess('SRT 字幕已下载!');
}

function formatSrtTime(seconds) {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = Math.floor(seconds % 60);
    const millis = Math.floor((seconds % 1) * 1000);

    return `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(secs).padStart(2, '0')},${String(millis).padStart(3, '0')}`;
}
