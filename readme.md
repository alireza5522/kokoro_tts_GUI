# Kokoro TTS GUI

A user-friendly graphical interface for [Kokoro TTS](https://github.com/remsky/Kokoro-TTS), enabling effortless text-to-speech generation with high-quality voices, multiple languages, and advanced audio processing options.

## Overview

Kokoro TTS GUI simplifies the powerful Kokoro TTS engine by providing an intuitive desktop application built with PyQt5. Whether you're a content creator, audiobook narrator, developer, or accessibility advocate, this tool removes the complexity of command-line usage while exposing all core features of Kokoro TTS.

**Key Features:**
- Clean, modern dark-themed interface
- Support for text input or file processing (`.txt`, `.epub`, `.pdf`)
- Extensive voice library with mix-and-match support and weights
- Multiple output formats (WAV, MP3)
- Chunk splitting with optional merging
- Live streaming playback
- Adjustable speaking speed and language selection
- Auto-rename, debug logging, and folder auto-open options
- Persistent settings across sessions
- Cross-platform support (Windows, macOS, Linux)

## Use Cases

- **Audiobook Production**: Convert books or long documents into natural-sounding audio with chapter splitting
- **Content Creation**: Generate voiceovers for videos, podcasts, and social media
- **Accessibility**: Create audio versions of written materials for visually impaired users
- **Language Learning**: Practice pronunciation with native-sounding voices in multiple languages
- **Game & App Development**: Quickly prototype character dialogue and UI narration
- **Personal Use**: Turn articles, notes, or emails into spoken audio for on-the-go listening

## Prerequisites

Before installing the GUI, ensure the following are available:

- **Kokoro TTS**: The core TTS engine must be installed and the `kokoro-tts` command available in your PATH.  
  [Installation instructions](https://github.com/remsky/Kokoro-TTS)

- **Python 3.8+**

- **Model and Voices files**: You will need the `.onnx` model and `.bin` voices file (typically downloaded separately via Kokoro TTS setup)

- **FFmpeg** (recommended): Required for MP3 encoding and advanced audio handling.  
  - Windows: Download from [ffmpeg.org](https://ffmpeg.org/download.html) or use `winget install ffmpeg`
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`

## Installation

1. **Clone or download the repository**

   ```bash
   git clone <your-repo-url>
   cd kokoro-tts-gui
   ```

2. **Create a virtual environment** (strongly recommended)

   **Windows:**
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   ```

   **macOS / Linux:**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

   *Note: If `requirements.txt` is not present, install the core dependency:*
   ```bash
   pip install PyQt5
   ```

4. **(Optional) Make the GUI executable**

   You can create a desktop shortcut or use tools like PyInstaller to package the application into a standalone executable.

## Usage

1. Launch the application:

   ```bash
   python GUI.py
   ```

2. **Configure core paths**:
   - Select your Kokoro TTS model (`.onnx`)
   - Select your voices file (`.bin`)

3. **Choose input**:
   - **From File**: Browse for `.txt`, `.epub`, or `.pdf`
   - **From Text**: Type or paste directly into the text area

4. **Set output options**:
   - Specify output audio file (`.wav` or `.mp3`)
   - Optional: Set split directory for chunked output

5. **Configure voice and settings**:
   - Select language and voice (supports multiple voices with weights, e.g., `af_alloy:0.7,am_adam:0.3`)
   - Adjust speed (0.1x – 5.0x)
   - Enable streaming, merging, debug logs, etc.

6. Click **Generate Audio** and monitor progress in the log panel.

Settings are automatically saved and restored on next launch.

## License

MIT License

Copyright (c) 2026 [Your Name / Project Owner]

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.