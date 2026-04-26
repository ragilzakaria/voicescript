from fastmcp import FastMCP
import analyzer
import json

# Create an MCP server
mcp = FastMCP("AudioAnalysisAgent")

@mcp.tool()
async def get_audio_metadata(file_path: str) -> str:
    """
    Extracts metadata (duration, bitrate, sample rate, channels) from an audio file.
    """
    try:
        metadata = await analyzer.get_metadata_async(file_path)
        return metadata.model_dump_json(indent=2)
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
async def detect_silence(file_path: str) -> str:
    """
    Detects silence segments in an audio file.
    """
    try:
        silence = await analyzer.detect_silence_async(file_path)
        return silence.model_dump_json(indent=2)
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
async def analyze_volume_and_clipping(file_path: str) -> str:
    """
    Analyzes average volume and checks for potential clipping.
    """
    try:
        stats = await analyzer.get_volume_stats_async(file_path)
        return stats.model_dump_json(indent=2)
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
async def generate_full_report(file_path: str) -> str:
    """
    Runs a comprehensive analysis of the audio file and returns a structured Pydantic report.
    """
    try:
        report = await analyzer.analyze_full_quality_async(file_path)
        return report.model_dump_json(indent=2)
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    mcp.run()
