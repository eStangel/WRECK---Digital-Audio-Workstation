import sounddevice
import soundfile
import time
from datetime import datetime
from pathlib import Path



SAMPLERATE = 44100  # 44.1 kHz
duration = 3        # Seconds to run recording

def test_recording(track_folder: Path, clip_name: datetime, duration=duration, samplerate=SAMPLERATE):
    recording = sounddevice.rec(frames=duration*samplerate, samplerate=samplerate, channels=1)
    print("Recording has started.")
    time.sleep(duration)
    clip_name = clip_name.strftime("%Y%m%d_%H%M%S_%f")
    soundfile.write(file=f"{track_folder}/{clip_name}.wav", data=recording, samplerate=samplerate)
    print("Recording has stopped.")

