from pathlib import Path
from openai import OpenAI
from config import config
import os
import asyncio

class TTS:
    def __init__(self):
        self.location = config.LOCATION
        self.client = None
        self.client_loaded = False
        self.speech_file_path = os.path.join(self.location, "output.wav")
        
        # Create output directory if needed.
        os.makedirs(self.location, exist_ok=True)
    
    async def load_client(self):
        """Load the OpenAI client asynchronously."""
        if self.client_loaded:
            return
        
        print("⏳ Initializing TTS client...")
        loop = asyncio.get_event_loop()
        self.client = await loop.run_in_executor(
            None,
            lambda: OpenAI()
        )
        self.client_loaded = True
        print("✓ TTS client ready")
        
    async def speech(self, text_from_llm):
        """Generate speech audio from text asynchronously."""
        if not text_from_llm:
            return None
        
        # Ensure client is loaded.
        if not self.client_loaded:
            await self.load_client()
        
        print(f"🔊 Generando audio: {text_from_llm[:50]}...")
        
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: self._generate_audio(text_from_llm)
        )
        
        print(f"✓ Audio generado: {self.speech_file_path}")
        return self.speech_file_path
    
    def _generate_audio(self, text):
        """Generate audio in a worker thread."""
        with self.client.audio.speech.with_streaming_response.create(
            model="gpt-4o-mini-tts",
            voice="shimmer",
            input=text,
            instructions="Speak in Spanish with clear pronunciation, natural pacing, and a friendly tone.",
        ) as response:
            response.stream_to_file(self.speech_file_path)
