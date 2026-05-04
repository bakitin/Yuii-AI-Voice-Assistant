from faster_whisper import WhisperModel
from config import config
import asyncio

class STTWorker:

    def __init__(self):
        self.model = None
        self.model_loading = False
        self.model_loaded = False

    async def load_model(self):
        """Load the Whisper model asynchronously."""
        if self.model_loaded or self.model_loading:
            return
        
        self.model_loading = True
        print("⏳ Loading Whisper model...")
        
        loop = asyncio.get_event_loop()
        self.model = await loop.run_in_executor(
            None,
            lambda: WhisperModel("large-v3-turbo", device="cuda", compute_type="int8")
        )
        
        self.model_loaded = True
        self.model_loading = False
        print("✓ Whisper model loaded")

    async def process(self, audio_input):
        """Transcribe audio to text asynchronously."""
        if audio_input is None:
            print("❌ STT: audio_input is None")
            return None
        
        # Validate that audio contains samples.
        if len(audio_input) == 0:
            print("❌ STT: audio_input is empty")
            return None
        
        print(f"📊 Audio info: shape={audio_input.shape}, dtype={audio_input.dtype}")
            
        # Ensure model is loaded.
        if not self.model_loaded:
            await self.load_model()
        
        print("🔄 Transcribing audio...")
        
        loop = asyncio.get_event_loop()
        segments, info = await loop.run_in_executor(
            None,
            lambda: self.model.transcribe(
                audio_input,
                beam_size=5,
                language="es",
                task="transcribe"
            )
        )
        
        # Convert generator to list for reusable checks.
        segments_list = list(segments)
        
        if not segments_list:
            print("⚠️  No speech segments detected in the audio")
            return None
        
        text = " ".join([segment.text for segment in segments_list]).strip()
        
        if not text:
            print("⚠️  Empty transcription (possible silence or noise)")
            return None
        
        print(f"✓ Transcription: {text[:100]}...")
        return text