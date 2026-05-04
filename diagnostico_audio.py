"""Diagnostics script for audio capture and transcription checks."""
import asyncio
import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write
import os
from config import config

async def test_microphone():
    """Basic microphone check."""
    print("\n" + "="*60)
    print("TEST 1: Microphone Verification")
    print("="*60 + "\n")
    
    # List audio devices
    print("📋 Available audio devices:")
    print(sd.query_devices())
    print()
    
    # Get default input device
    default_input = sd.query_devices(kind='input')
    print("🎤 Default input device:")
    print(f"   Name: {default_input['name']}")
    print(f"   Channels: {default_input['max_input_channels']}")
    print(f"   Sample Rate: {default_input['default_samplerate']}")
    print()

async def test_audio_capture():
    """Short audio capture test."""
    print("\n" + "="*60)
    print("TEST 2: Audio Capture")
    print("="*60 + "\n")
    
    print("🎤 Speak for 3 seconds...")
    print("   (Say something like: 'Hello, this is a test')")
    print()
    
    duration = 3  # seconds
    audio_blocks = []
    
    def callback(indata, frames, time, status):
        if status:
            print(f"Status: {status}")
        audio_blocks.append(indata.copy())
    
    # Record
    stream = sd.InputStream(
        samplerate=config.SAMPLE_RATE,
        channels=config.CHANNELS,
        blocksize=config.BLOCKSIZE,
        dtype=config.DTYPE,
        callback=callback
    )
    
    stream.start()
    await asyncio.sleep(duration)
    stream.stop()
    stream.close()
    
    # Analyze captured audio
    if not audio_blocks:
        print("❌ No audio blocks were captured")
        return None
    
    audio_data = np.concatenate(audio_blocks, axis=0)
    
    # If stereo, convert to mono
    if audio_data.ndim == 2:
        audio_data = audio_data.mean(axis=1)
    
    audio_data = audio_data.flatten()
    
    print("✓ Captured audio:")
    print(f"   Blocks: {len(audio_blocks)}")
    print(f"   Shape: {audio_data.shape}")
    print(f"   Dtype: {audio_data.dtype}")
    print(f"   Duration: {len(audio_data) / config.SAMPLE_RATE:.2f} seconds")
    print(f"   Peak amplitude: {np.max(np.abs(audio_data)):.4f}")
    print(f"   Average amplitude: {np.mean(np.abs(audio_data)):.4f}")
    print()
    
    # Validate signal level
    max_amplitude = np.max(np.abs(audio_data))
    if max_amplitude < 0.01:
        print("⚠️  WARNING: Very low amplitude (possible microphone issue)")
        print("   Check that:")
        print("   - The microphone is connected")
        print("   - Microphone input volume is high enough")
        print("   - The correct microphone is selected in Windows")
    else:
        print("✓ Audio amplitude looks good")
    
    # Save test WAV
    temp_dir = "temp_test"
    os.makedirs(temp_dir, exist_ok=True)
    wav_path = os.path.join(temp_dir, "test_audio.wav")
    
    # Convert to int16 for WAV
    audio_int16 = (audio_data * 32767).astype(np.int16)
    write(wav_path, config.SAMPLE_RATE, audio_int16)
    
    print(f"💾 Audio saved to: {wav_path}")
    print("   Play it back to verify capture quality")
    print()
    
    return audio_data

async def test_transcription(audio_data):
    """Whisper transcription test."""
    print("\n" + "="*60)
    print("TEST 3: Whisper Transcription")
    print("="*60 + "\n")
    
    if audio_data is None:
        print("❌ No audio available for transcription")
        return
    
    from stt.worker import STTWorker
    
    stt = STTWorker()
    
    print("⏳ Loading Whisper model...")
    await stt.load_model()
    
    print("🔄 Transcribing...")
    text = await stt.process(audio_data)
    
    if text:
        print("\n✅ TRANSCRIPTION SUCCESSFUL:")
        print(f"   '{text}'")
        print()
    else:
        print("\n❌ TRANSCRIPTION FAILED (empty text)")
        print("\n🔍 Possible causes:")
        print("   1. You did not speak during recording")
        print("   2. The microphone is not capturing correctly")
        print("   3. Microphone volume is too low")
        print("   4. Audio contains only silence or noise")
        print()

async def test_full_pipeline():
    """Full pipeline test."""
    print("\n" + "="*60)
    print("TEST 4: Full Pipeline (LLM + TTS)")
    print("="*60 + "\n")
    
    # Capture audio
    print("🎤 Speak for 5 seconds...")
    await asyncio.sleep(1)
    
    audio_data = await test_audio_capture()
    
    if audio_data is None:
        print("❌ No audio was captured")
        return
    
    # Transcribe
    from stt.worker import STTWorker
    stt = STTWorker()
    await stt.load_model()
    
    text = await stt.process(audio_data)
    
    if not text:
        print("❌ Could not transcribe audio")
        return
    
    print(f"📝 Text: {text}")
    
    # LLM
    from llm_client.worker import LLM
    llm = LLM()
    
    print("\n💬 Sending text to LLM...")
    response = await llm.chat(text)
    
    if response:
        print(f"🤖 Response: {response}")
    else:
        print("❌ No response was received from the LLM")

async def main():
    """Run all diagnostics tests."""
    print("""
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║            YUII - AUDIO + STT DIAGNOSTICS               ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
    """)
    
    try:
        # Test 1: Check microphone
        await test_microphone()
        
        input("Press Enter to continue to the capture test...")
        
        # Test 2: Capture audio
        audio_data = await test_audio_capture()
        
        if audio_data is not None:
            input("Press Enter to continue to transcription...")
            
            # Test 3: Transcribe
            await test_transcription(audio_data)
        
        print("\n" + "="*60)
        print("📊 SUMMARY")
        print("="*60)
        print()
        print("If you saw '✅ TRANSCRIPTION SUCCESSFUL', everything is working.")
        print("If you saw '❌ TRANSCRIPTION FAILED', check:")
        print("  1. Microphone settings in Windows")
        print("  2. Microphone input volume")
        print("  3. Whether you spoke clearly during recording")
        print()
        
    except Exception as e:
        print(f"\n❌ Error while running tests: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    asyncio.run(main())
