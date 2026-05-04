# Yuii AI Voice Assistant

Yuii is an asynchronous voice assistant built in Python.
It captures microphone audio, transcribes speech with Whisper, sends text to an LLM via Ollama, and generates voice output with OpenAI TTS.

## Features

- Keyboard-based workflow (`X` to record, `Y` to stop and process)
- Async pipeline for responsive processing
- Parallel model preload during recording
- Basic conversation history support in the LLM client
- Audio diagnostics and component test scripts

## Technologies

- Python 3.11+
- `faster-whisper` for speech-to-text
- `ollama` Python client for local LLM inference
- `openai` SDK for text-to-speech
- `sounddevice`, `numpy`, `scipy` for audio capture and handling
- `python-dotenv` for environment configuration

## Installation

1. Create and activate a virtual environment:

```powershell
python -m venv venv
venv\Scripts\activate
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Configure environment variables in `.env`:

```env
OPENAI_API_KEY=YOUR_API_KEY
OLLAMA_MODEL=yuii
OLLAMA_BASE_URL=http://localhost:11434/api
ASSISTANT_NAME=Yuii
MODEL_PROVIDER=ollama
```

4. Ensure Ollama is running and the configured model is available.

## AI Setup

This project uses a local AI model via Ollama. A custom model configuration (Modelfile) is provided in the folder `modelfile_yuii_ollama`. The assistant is intended to run against a custom Ollama model instance created from that Modelfile.

- **Base model:** `llama3.1`
- **Custom Modelfile:** `modelfile_yuii_ollama/ModelFileYuii`
- **Recommended Ollama instance name:** `yuii` (the environment variable `OLLAMA_MODEL` in `.env` is set to this by default).
- **Default variant:** `llama3.1-8b` (recommended). You may use other variants if you prefer, but ensure the Ollama instance you create matches the settings specified in the Modelfile.
- **Download / documentation:** https://ollama.com/library/llama3.1

Setup steps

1. Install Ollama following the official instructions for your OS.
2. Pull the base model:

```bash
ollama pull llama3.1
# Or pull the 8b variant explicitly:
ollama pull llama3.1:8b
```

3. Create the custom model using the provided Modelfile (run from the project root):

```bash
ollama create yuii -f ./modelfile_yuii_ollama/ModelFileYuii
```

4. Ensure the Ollama service is running and the API is reachable. For local testing you can start the Ollama server (if required by your installation):

```bash
ollama serve
```

Notes

- Make sure `OLLAMA_BASE_URL` and `OLLAMA_MODEL` in your `.env` match the running Ollama service and model name (for example, `yuii`).
- Do not commit real API keys or secrets to source control.

### Model File Configuration

Inside the ModelFile, there is a section called `{USER NAME}` where you should specify the name of the user who will interact with the system prompt.

This allows the assistant to personalize its behavior and responses accordingly.

Additionally, the ModelFile can be customized to define specific behaviors, rules, or configurations for the assistant. You can adjust these settings based on your needs to tailor how the assistant operates.

## Usage

Run the assistant:

```powershell
python main.py
```

Or use the Windows startup script:

```powershell
start_yuii.bat
```

Controls:

- `X`: Start recording
- `Y`: Stop recording and process request
- `Ctrl+C`: Exit

## Diagnostics and Testing

- Audio + STT diagnostics:

```powershell
python diagnostico_audio.py
```

- Component checks:

```powershell
python test_components.py
```

## Project Structure

```text
audio_recorder/worker.py   Audio capture
stt/worker.py              Speech-to-text (Whisper)
llm_client/worker.py       LLM client (Ollama)
tts/worker.py              Text-to-speech (OpenAI)
config/config.py           Runtime configuration
main.py                    Orchestrator
diagnostico_audio.py       Diagnostics script
test_components.py         Component test suite
```

## Notes

- This project is currently optimized for Windows keyboard handling (`msvcrt`).
- STT is configured for Spanish transcription (`language="es"`).
- Keep credentials in `.env` and never commit real secrets to source control.

- A dynamic memory system is currently under development to improve conversational continuity and context management for the assistant.
