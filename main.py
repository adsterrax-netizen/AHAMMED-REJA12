"""Application entry point; bundled executable is REJA_AI.exe."""
import sys, os, ctypes
from glidepilot import run_gui, self_test
def diagnose():
    print("REJA AI diagnostic (no credentials displayed)")
    print("Platform:",sys.platform)
    print("Python runtime:",sys.version.split()[0])
    if os.name=="nt":
        print("Microphone devices:",ctypes.windll.winmm.waveInGetNumDevs())
        print("Speaker devices:",ctypes.windll.winmm.waveOutGetNumDevs())
        import sounddevice as sd
        print("PortAudio:",sd.get_portaudio_version())
        print("Windows desktop API: available")
    else: print("Native Windows automation unavailable on this OS")
if __name__=="__main__":
    if "--self-test" in sys.argv:raise SystemExit(self_test())
    if "--diagnose" in sys.argv:diagnose()
    elif "--gui-smoke-test" in sys.argv:run_gui(smoke=True)
    else:run_gui()
