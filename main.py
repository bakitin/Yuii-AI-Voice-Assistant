"""Yuii optimized voice assistant with X/Y keyboard workflow."""
import asyncio
import sys
from audio_recorder.worker import audioRecorder
from stt.worker import STTWorker
from llm_client.worker import LLM
from tts.worker import TTS

# Windows-only non-blocking key detection
try:
    import msvcrt
    WINDOWS = True
except ImportError:
    WINDOWS = False


class Orchestrator:
    def __init__(self):
        print("\n" + "="*60)
        print("🚀 Initializing Yuii - Voice Assistant")
        print("="*60 + "\n")
        
        self.recorder = audioRecorder()
        self.stt = STTWorker()
        self.llm = LLM()
        self.tts = TTS()
        
        self.is_recording = False
        self.models_preloaded = False
        
        print("✓ All components initialized\n")

    async def preload_models(self):
        """Preload heavy models in parallel."""
        if self.models_preloaded:
            return
        
        print("⏳ Preloading models while you record...\n")
        
        # Load STT and TTS concurrently
        await asyncio.gather(
            self.stt.load_model(),
            self.tts.load_client()
        )
        
        self.models_preloaded = True
        print("\n✓ Models preloaded and ready\n")

    async def wait_for_key(self, target_key):
        """Wait until a specific key is pressed (Windows)."""
        if not WINDOWS:
            # Fallback for non-Windows systems
            input(f"Press Enter to simulate key '{target_key}'...")
            return
        
        target_key_lower = target_key.lower()
        target_key_upper = target_key.upper()
        
        while True:
            if msvcrt.kbhit():
                key = msvcrt.getch().decode('utf-8', errors='ignore')
                if key.lower() == target_key_lower:
                    return
            await asyncio.sleep(0.05)

    async def start_recording_flow(self):
        """Start recording and preload models concurrently."""
        self.recorder.start_record()
        self.is_recording = True
        
        # Start model preload in parallel with recording
        if not self.models_preloaded:
            asyncio.create_task(self.preload_models())

    async def stop_recording_flow(self):
        """Stop recording and return audio data."""
        self.is_recording = False
        return self.recorder.stop_recording()

    async def process_pipeline(self, audio_input):
        """Complete pipeline: Audio -> Text -> LLM -> TTS."""
        if audio_input is None:
            print("⚠️  No audio to process (None)")
            return
        
        if len(audio_input) == 0:
            print("⚠️  Captured audio is empty (0 samples)")
            return
        
        # Ensure models are loaded
        await self.preload_models()
        
        print("\n" + "="*60)
        print("🔄 Processing audio...")
        print("="*60 + "\n")
        
        # 1. STT transcription
        text = await self.stt.process(audio_input)
        if not text or not text.strip():
            print("⚠️  Could not transcribe audio (empty text or silence)")
            print("💡 Tip: Speak clearly and verify your microphone is working")
            return
        
        # 2. LLM processing
        llm_response = await self.llm.chat(text)
        if not llm_response:
            print("⚠️  No response received from the LLM")
            return
        
        # 3. TTS synthesis
        audio_output = await self.tts.speech(llm_response)
        
        print("\n" + "="*60)
        print("✅ Pipeline completed")
        print("="*60 + "\n")
        
        return audio_output

    async def run(self):
        """Main loop with X/Y key controls."""
        print("="*60)
        print("🎤 Yuii is ready")
        print("="*60)
        print("\n📌 Controls:")
        print("   X - Start recording")
        print("   Y - Stop recording and process")
        print("   Q - Exit program")
        print("\n💡 Tip: Models preload automatically while you record\n")
        print("="*60 + "\n")
        
        try:
            while True:
                # Wait for X to start
                print("⏸️  Waiting... (press X to record)")
                await self.wait_for_key('x')
                
                # Start recording and preload concurrently
                await self.start_recording_flow()
                
                # Wait for Y to stop
                await self.wait_for_key('y')
                
                # Stop recording
                audio = await self.stop_recording_flow()
                
                # Process the full pipeline
                await self.process_pipeline(audio)
                
                print("\n✓ Ready for the next recording\n")

                
        
        except KeyboardInterrupt:
            print("\n\n🛑 Stopping Yuii...")
            print("👋 Goodbye!\n")
            sys.exit(0)
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)


async def main():
    """Main entry point."""
    orchestrator = Orchestrator()
    await orchestrator.run()


if __name__ == "__main__":
    # Check operating system
    if not WINDOWS:
        print("⚠️  Non-Windows system detected")
        print("X/Y controls will fallback to Enter\n")
    
    # Run async loop
    asyncio.run(main())