import sounddevice as sd
import numpy as np
from collections import deque
from config import config
import asyncio

class audioRecorder:
    def __init__(self):
        self.audio_blocks = deque()
        self.stream = None
        self.is_recording = False

    def start_record(self):
        """Start audio recording."""
        self.audio_blocks.clear()
        self.is_recording = True
        
        self.stream = sd.InputStream(
            samplerate=config.SAMPLE_RATE,
            channels=config.CHANNELS,
            blocksize=config.BLOCKSIZE,
            dtype=config.DTYPE,
            callback=self._callback
        )
        self.stream.start()
        print("🔴 Recording... (press Y to stop)")

    def _callback(self, indata, frames, time, status):
        """Audio callback used to collect input blocks."""
        if self.is_recording:
            self.audio_blocks.append(indata.copy())

    def stop_recording(self):
        """Stop recording and return audio array."""
        self.is_recording = False
        
        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None
        
        print("⏹️  Recording stopped")
        return self.merge_blocks()

    def merge_blocks(self):
        """Merge all captured blocks into a single array."""
        if not self.audio_blocks:
            print("⚠️  No audio captured (0 blocks)")
            return None
        
        print(f"📊 Merging {len(self.audio_blocks)} audio blocks...")
        
        audio_input = np.concatenate(list(self.audio_blocks), axis=0)
        
        # Convert stereo/mono float32 input into Whisper-friendly mono audio.
        if audio_input.ndim == 2:
            # If stereo, average channels to mono.
            audio_input = audio_input.mean(axis=1)
        
        # Flatten output if needed.
        audio_input = audio_input.flatten()
        
        print(f"✓ Captured audio: {len(self.audio_blocks)} blocks")
        print(f"📊 Shape final: {audio_input.shape}, dtype: {audio_input.dtype}")
        print(f"📊 Approximate duration: {len(audio_input) / config.SAMPLE_RATE:.2f} seconds")
        
        self.audio_blocks.clear()
        return audio_input

    # Backward-compatible alias kept for existing imports/calls.
    def unir_blocks(self):
        return self.merge_blocks()