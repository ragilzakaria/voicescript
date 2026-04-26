import asyncio
import json
import re
import os
from pydantic import BaseModel
from typing import List, Optional

# --- Models ---

class AudioMetadata(BaseModel):
    duration_seconds: float
    bitrate: int
    sample_rate: int
    channels: int

class SilenceSegment(BaseModel):
    start: float
    end: float
    duration: float

class SilenceStats(BaseModel):
    segments: List[SilenceSegment]
    total_silence_duration: float

class VolumeStats(BaseModel):
    avg_volume_db: float
    max_volume_db: float
    clipping_detected: bool

class AudioReport(BaseModel):
    file_name: str
    metadata: AudioMetadata
    silence: SilenceStats
    volume: VolumeStats
    issues: List[str]
    silence_ratio: float
    transcript: Optional[str] = None

# --- Core Async Functions ---

async def get_metadata_async(file_path: str) -> AudioMetadata:
    """
    Extracts metadata using ffprobe asynchronously.
    """
    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        file_path
    ]
    proc = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    stdout, stderr = await proc.communicate()
    
    if proc.returncode != 0:
        raise Exception(f"ffprobe failed: {stderr.decode()}")
    
    data = json.loads(stdout.decode())
    format_info = data.get("format", {})
    streams = data.get("streams", [])
    
    audio_stream = next((s for s in streams if s.get("codec_type") == "audio"), {})
    
    return AudioMetadata(
        duration_seconds=float(format_info.get("duration", 0)),
        bitrate=int(format_info.get("bit_rate", 0)),
        sample_rate=int(audio_stream.get("sample_rate", 0)),
        channels=int(audio_stream.get("channels", 0))
    )

async def detect_silence_async(file_path: str, noise_db: str = "-30dB", duration: float = 2.0) -> SilenceStats:
    """
    Detects silence segments using ffmpeg asynchronously.
    """
    cmd = [
        "ffmpeg",
        "-i", file_path,
        "-af", f"silencedetect=noise={noise_db}:d={duration}",
        "-f", "null",
        "-"
    ]
    proc = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    _, stderr = await proc.communicate()
    
    stderr_text = stderr.decode()
    silence_starts = re.findall(r"silence_start: ([\d\.]+)", stderr_text)
    silence_ends = re.findall(r"silence_end: ([\d\.]+) \| silence_duration: ([\d\.]+)", stderr_text)
    
    segments = []
    total_silence_duration = 0.0
    for i in range(min(len(silence_starts), len(silence_ends))):
        start = float(silence_starts[i])
        end = float(silence_ends[i][0])
        dur = float(silence_ends[i][1])
        segments.append(SilenceSegment(start=start, end=end, duration=dur))
        total_silence_duration += dur
        
    return SilenceStats(segments=segments, total_silence_duration=total_silence_duration)

async def get_volume_stats_async(file_path: str) -> VolumeStats:
    """
    Analyzes audio volume and clipping using volumedetect asynchronously.
    """
    cmd = [
        "ffmpeg",
        "-i", file_path,
        "-af", "volumedetect",
        "-f", "null",
        "-"
    ]
    proc = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    _, stderr = await proc.communicate()
    
    stderr_text = stderr.decode()
    mean_volume = re.search(r"mean_volume: ([\-\d\.]+) dB", stderr_text)
    max_volume = re.search(r"max_volume: ([\-\d\.]+) dB", stderr_text)
    
    is_clipping = False
    if max_volume:
        max_v = float(max_volume.group(1))
        if max_v >= 0.0:
            is_clipping = True
            
    return VolumeStats(
        avg_volume_db=float(mean_volume.group(1)) if mean_volume else 0.0,
        max_volume_db=float(max_volume.group(1)) if max_volume else 0.0,
        clipping_detected=is_clipping
    )

async def transcribe_audio_async(file_path: str, client) -> Optional[str]:
    """
    Transcribes audio using OpenAI Whisper API.
    Expects an initialized OpenAI client (sync or async depending on implementation).
    """
    if not client:
        return None
        
    try:
        # Note: We use the sync client's audio.transcriptions.create for simplicity
        # or AsyncOpenAI if using cli_async.
        with open(file_path, "rb") as audio_file:
            transcript = await asyncio.to_thread(
                client.audio.transcriptions.create,
                model="whisper-1",
                file=audio_file
            )
            return transcript.text
    except Exception as e:
        return f"[Transcription Error: {str(e)}]"

async def analyze_full_quality_async(file_path: str, client=None) -> AudioReport:
    """
    Combines metadata, silence, volume, and transcription into a single report.
    """
    # Run analysis concurrently
    metadata_task = get_metadata_async(file_path)
    silence_task = detect_silence_async(file_path)
    volume_task = get_volume_stats_async(file_path)
    transcription_task = transcribe_audio_async(file_path, client)
    
    metadata, silence, volume, transcript = await asyncio.gather(
        metadata_task, silence_task, volume_task, transcription_task
    )
    
    duration = metadata.duration_seconds
    silence_ratio = silence.total_silence_duration / duration if duration > 0 else 0
    
    issues = []
    if silence_ratio > 0.1:
        issues.append(f"High silence ratio detected: {silence_ratio:.2%}")
    for seg in silence.segments:
        if seg.duration > 5:
            issues.append(f"Long silence detected between {seg.start}s–{seg.end}s")
    if volume.clipping_detected:
        issues.append("Potential audio clipping detected (max volume at 0dB)")
    if volume.avg_volume_db < -30:
        issues.append("Unusually low average volume detected")

    return AudioReport(
        file_name=os.path.basename(file_path),
        metadata=metadata,
        silence=silence,
        volume=volume,
        issues=issues,
        silence_ratio=round(silence_ratio, 4),
        transcript=transcript
    )

if __name__ == "__main__":
    import sys
    async def _test():
        if len(sys.argv) > 1:
            report = await analyze_full_quality_async(sys.argv[1])
            print(report.model_dump_json(indent=2))
    asyncio.run(_test())
