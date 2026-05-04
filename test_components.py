"""Quick test suite for individual components."""
import asyncio
import sys
import os

# Add project root directory to path.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


async def test_recorder():
    """Test audio recorder behavior."""
    print("\n" + "="*60)
    print("TEST 1: Audio Recorder")
    print("="*60)
    
    from audio_recorder.worker import audioRecorder
    
    recorder = audioRecorder()
    
    print("✓ Recorder created")
    print("\nSimulating recording (without real audio)...")
    
    # Simulate recorded blocks.
    import numpy as np
    recorder.audio_blocks.append(np.zeros((1000, 1), dtype='float32'))
    
    audio = recorder.merge_blocks()
    
    if audio is not None:
        print(f"✓ Audio processed: shape={audio.shape}")
        return True
    else:
        print("❌ Error processing audio")
        return False


async def test_stt():
    """Test STT worker model loading."""
    print("\n" + "="*60)
    print("TEST 2: STT Worker (Model Load)")
    print("="*60)
    
    from stt.worker import STTWorker
    
    stt = STTWorker()
    
    print("⏳ Loading Whisper model...")
    await stt.load_model()
    
    if stt.model_loaded:
        print("✓ Whisper model loaded successfully")
        return True
    else:
        print("❌ Failed to load Whisper model")
        return False


async def test_llm():
    """Test LLM worker connectivity."""
    print("\n" + "="*60)
    print("TEST 3: LLM Worker")
    print("="*60)
    
    from llm_client.worker import LLM
    
    llm = LLM()
    
    print("Sending test message...")
    response = await llm.chat("Hola, responde solo 'OK' si me lees")
    
    if response:
        print(f"✓ Respuesta recibida: {response[:100]}")
        return True
    else:
        print("❌ No response received from LLM")
        return False


async def test_tts():
    """Test TTS worker client loading."""
    print("\n" + "="*60)
    print("TEST 4: TTS Worker (Carga de Cliente)")
    print("="*60)
    
    from tts.worker import TTS
    
    # Verify API key
    if not os.environ.get("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not found in environment")
        print("   Add: OPENAI_API_KEY=YOUR_API_KEY in .env")
        return False
    
    tts = TTS()
    
    print("⏳ Initializing TTS client...")
    await tts.load_client()
    
    if tts.client_loaded:
        print("✓ TTS client loaded successfully")
        return True
    else:
        print("❌ Failed to load TTS client")
        return False


async def test_async_flow():
    """Test asynchronous parallel loading flow."""
    print("\n" + "="*60)
    print("TEST 5: Parallel Model Loading")
    print("="*60)
    
    from stt.worker import STTWorker
    from tts.worker import TTS
    
    stt = STTWorker()
    tts = TTS()
    
    print("⏳ Loading STT and TTS in parallel...")
    
    import time
    start = time.time()
    
    await asyncio.gather(
        stt.load_model(),
        tts.load_client()
    )
    
    elapsed = time.time() - start
    
    print(f"\n✓ Parallel loading completed in {elapsed:.2f} seconds")
    print(f"  - STT loaded: {stt.model_loaded}")
    print(f"  - TTS loaded: {tts.client_loaded}")
    
    return stt.model_loaded and tts.client_loaded


async def run_all_tests():
    """Run all tests."""
    print("\n" + "="*60)
    print("🧪 TEST SUITE - YUII COMPONENTS")
    print("="*60)
    
    results = {}
    
    # Test 1: Recorder
    try:
        results['Recorder'] = await test_recorder()
    except Exception as e:
        print(f"❌ Error in Recorder test: {e}")
        results['Recorder'] = False
    
    # Test 2: STT
    try:
        results['STT'] = await test_stt()
    except Exception as e:
        print(f"❌ Error in STT test: {e}")
        results['STT'] = False
    
    # Test 3: LLM
    try:
        results['LLM'] = await test_llm()
    except Exception as e:
        print(f"❌ Error in LLM test: {e}")
        results['LLM'] = False
    
    # Test 4: TTS
    try:
        results['TTS'] = await test_tts()
    except Exception as e:
        print(f"❌ Error in TTS test: {e}")
        results['TTS'] = False
    
    # Test 5: Async Flow
    try:
        results['Async Flow'] = await test_async_flow()
    except Exception as e:
        print(f"❌ Error in Async Flow test: {e}")
        results['Async Flow'] = False
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print("\n" + "="*60)
    print(f"Total: {passed}/{total} tests passed")
    print("="*60 + "\n")
    
    if passed == total:
        print("🎉 All tests passed. The system is ready.\n")
        print("Run: python main.py")
    else:
        print("⚠️  Some tests failed. Review the errors above.\n")


if __name__ == "__main__":
    # Load environment variables.
    from dotenv import load_dotenv
    load_dotenv()
    
    print("""
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║             YUII - COMPONENT TEST SUITE                 ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
    
This script verifies all core components before running
the full assistant workflow.
    """)
    
    asyncio.run(run_all_tests())
