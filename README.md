# Audio Analysis Agent (ffmpeg + LLM)

This system analyzes audio files (e.g., court deposition recordings) to extract metadata, detect quality issues (silence, clipping, volume), and generate structured JSON reports with AI-powered insights.

## Features
- **High-Performance Async Pipeline**: Refactored core to use `asyncio`, processing multiple files concurrently for maximum speed.
- **Pydantic Data Validation**: All data is modeled and validated using Pydantic, ensuring production-ready reliability.
- **The "Fix-it" Agent**: AI doesn't just find issues; it generates the exact `ffmpeg` commands needed to fix them.
- **Integrated Transcription**: Automatically transcribes audio using OpenAI Whisper.
- **Audio Health Dashboard**: Generates a professional `REPORT.md` with health scores and summaries.
- **MCP Server**: Expose analysis tools via Model Context Protocol (FastMCP) for agentic workflows.

## Prerequisites
- Python 3.10+
- `ffmpeg` and `ffprobe` installed and in your PATH.
- OpenAI API Key (optional, for LLM insights).

## Installation
1. Clone the repository.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. (Optional) Create a `.env` file with your OpenAI API key:
   ```env
   OPENAI_API_KEY=your_api_key_here
   ```
   *Note: The system is configured to use the Vocareum OpenAI proxy (`https://openai.vocareum.com/v1`).*

## Usage

### 1. Batch Processing (CLI)
Place your audio files in the `audio/` folder and run:
```bash
python cli.py
```
This will generate `output_reports.json` with analysis for all files.

### 2. MCP Server
To start the MCP server and expose the tools to an agent (like Claude Desktop or other MCP-compatible clients):
```bash
python mcp_server.py
```

### 3. Individual Analysis
You can also run the core analyzer directly:
```bash
python analyzer.py audio/moonlight-plaza.mp3
```

## Architecture Decisions
- **Core Library (`analyzer.py`)**: Decoupled from the CLI and MCP layers to ensure reusability and testability. It uses robust regex parsing for `ffmpeg`'s stderr output.
- **OpenAI Integration**: Used to transform technical metrics (e.g., `-18dB mean volume`) into actionable advice (e.g., "Increase microphone gain").
- **FastMCP**: Chosen for the bonus task to demonstrate how audio analysis tools can be dynamically called by an AI agent.

## Example Output
```json
{
  "file_name": "bad_audio.mp3",
  "metadata": {
    "duration_seconds": 12.5,
    "bitrate": 128000,
    "sample_rate": 44100,
    "channels": 2
  },
  "audio_quality": {
    "silence_ratio": 0.45,
    "clipping_detected": true,
    "avg_volume_db": -5.2
  },
  "issues": [
    "High silence ratio detected: 45.00%",
    "Potential audio clipping detected (max volume at 0dB)"
  ],
  "insights": "Summary: This audio has significant silence and evidence of clipping. Suggestion: Check recording levels to prevent distortion and trim leading/trailing silence."
}
```



This project is a technical assessment for the AI Engineering role at VoiceScript