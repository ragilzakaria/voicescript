# 🧪 AI Engineer Assessment

## Overview

```yaml
Title: Audio Analysis Agent (ffmpeg + LLM)

Goal: Build an AI-powered system that analyses audio files and produces structured insights
```

---

## Core Task

```md
You are given a set of audio files (court deposition recordings).

Build a system that:

1. Extracts audio metadata using ffprobe / ffmpeg
2. Analyses audio quality (e.g. silence, clipping, noise)
3. Produces a structured JSON report
4. Uses an LLM (or rules) to generate human-readable insights
```

---

## Required Features

### 1. Audio Analysis (ffmpeg / ffprobe)

* Extract:

  * duration
  * bitrate
  * sample rate
  * channels

* Detect:

  * silence segments
  * unusually low volume
  * potential clipping

---

### 2. Structured Output

```json
{
  "file_name": "deposition_001.wav",
  "duration_seconds": 3600,
  "audio_quality": {
    "silence_ratio": 0.12,
    "clipping_detected": false,
    "avg_volume_db": -18
  },
  "issues": [
    "Long silence detected between 1200–1500s"
  ]
}
```

---

### 3. LLM Layer

Use an LLM to:

* Summarise audio quality
* Suggest actions:

Example:

```text
"This audio is mostly usable but contains extended silence segments. Recommend trimming silence and checking microphone levels for future recordings."
```

---

## Optional

### Agentic Approach

```yaml
Build an agent that:
- decides which ffmpeg commands to run
- calls tools dynamically
- composes a final report
```

---

### MCP Server (FastMCP)

```yaml
Expose ffmpeg tools via MCP:

tools:
  - get_audio_metadata
  - detect_silence
  - detect_clipping
```

---

### Batch Processing

* Process multiple files
* Aggregate insights

---

## Deliverables

```yaml
- Code (Python preferred - Github link)
- README (architecture + decisions)
- Example outputs
- Instructions to run
```

---

## Evaluation Criteria

```yaml
Technical:
- Correct use of ffmpeg / ffprobe
- Clean, structured outputs
- Code quality

AI Capability:
- Effective use of LLM (not just trivial prompt)
- Thoughtful output interpretation

Systems Thinking:
- Pipeline design
- Extensibility

Bonus:
- Agent design
- MCP integration
```


**Role:** AI Engineer (LLM / Audio Intelligence)

**Location:** South Jakarta (Hybrid)

**Type:** Full-time

## About AutoScript

AutoScript is building next-generation AI systems for legal transcription and deposition workflows. We combine real-time speech recognition, LLM pipelines, and structured data extraction to transform how legal teams work with audio and transcripts.

## What You’ll Work On

You will build systems that process and understand audio at scale, including:

* Analysing audio files using tools like ffmpeg / ffprobe
* Designing pipelines for transcription post-processing (LLMs + rules)
* Extracting structured data (entities, speakers, timestamps)
* Building evaluation and validation systems for AI outputs
* Improving robustness and accuracy of real-world AI systems

This role sits at the intersection of **systems engineering + applied AI**.

## Responsibilities

* Build and maintain audio analysis pipelines (ffmpeg, signal-level insights)
* Design LLM-powered post-processing for transcripts
* Implement structured output extraction (NER, metadata, formatting)
* Define evaluation metrics and validation frameworks
* Work closely with fullstack and QA engineers to productionise systems
* Optimise performance and cost of AI pipelines

## Requirements

* 2+ years experience in AI / ML / NLP engineering
* Strong Python skills
* Experience working with LLM APIs or open-source models
* Familiarity with embeddings, vector search, or NLP pipelines
* Ability to work with real-world data (messy, noisy inputs)

## Nice to Have

* Experience with audio processing or speech systems
* Experience with ffmpeg / ffprobe
* Familiarity with agent frameworks or tool-calling systems
* Experience designing evaluation pipelines for AI systems

## Application Process

As part of your application, you will complete a short technical assessment involving:

* audio analysis (ffmpeg / metadata extraction)
* structured output generation
* optional agent-based design

We are looking for builders who can design real systems—not just call APIs.