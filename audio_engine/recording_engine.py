import sounddevice as sd
import soundfile as sf
import queue
import threading
from datetime import datetime
from pathlib import Path

from services import get_track_folder
from repositories import Clips, ClipRepo


DEFAULT_SAMPLERATE = 44100
DEFAULT_BLOCKSIZE = 512
DEFAULT_BUFFERSIZE = 20
DEFAULT_DEVICE = None
DEFAULT_CHANNELS = 1


def select_input_device(device_identifier=None):
    """Select and validate an input device."""
    devices = sd.query_devices()
    if isinstance(device_identifier, int):  # int  --> device index
        return device_identifier
    elif isinstance(device_identifier, str):  # str  --> substring match
        for index, device in enumerate(devices):
            if device_identifier.lower() in device["name"].lower():
                return index
    else:
        return None  # None --> system default


def list_input_devices():
    devices = sd.query_devices()
    print(f" Available audio devices:\n{devices}")


class RecordingEngine:

    def __init__(
            self,
            samplerate=DEFAULT_SAMPLERATE,
            blocksize=DEFAULT_BLOCKSIZE,
            buffersize=DEFAULT_BUFFERSIZE,
            device=DEFAULT_DEVICE,
            channels=DEFAULT_CHANNELS
    ):
        self.samplerate = samplerate
        self.blocksize = blocksize
        self.buffersize = buffersize
        self.device = device
        self.channels = channels
        self.queue = None
        self.stream = None
        self.file = None
        self.writer_thread = None
        self.is_recording = False
        self.created_at = None

    def _callback(self, indata, frames, time, status):
        assert frames == self.blocksize

        if status.input_overflow:
            print("Input overflow!")
            raise sd.CallbackAbort

        try:
            self.queue.put_nowait(indata.copy())
        except queue.Full:
            raise sd.CallbackAbort

    def start(self, project_name, track_name):
        """Called by API router. Starts recording."""
        # Guard against double recording
        if self.is_recording:
            raise RuntimeError("Recording already running")

        # Build file path
        self.created_at = datetime.now()
        track_dir: Path = get_track_folder(project_name, track_name)
        filename = self.created_at.strftime("%Y%m%d_%H%M%S_%f")
        clip_file = track_dir / f"{filename}.wav"

        # Initialize queue
        self.queue = queue.Queue(maxsize=self.buffersize)

        # Open soundfile
        self.file = sf.SoundFile(
            file=clip_file,
            mode='w',
            samplerate=self.samplerate,
            channels=self.channels,
            format='WAV'
        )

        # Start writer thread
        self.writer_thread = threading.Thread(
            target=self._writer_thread,
            daemon=True
        )
        self.writer_thread.start()

        # Open and start input stream
        self.stream = sd.InputStream(
            samplerate=self.samplerate,
            channels=self.channels,
            blocksize=self.blocksize,
            callback=self._callback
        )
        self.stream.start()

        # Set flag
        self.is_recording = True

    def _writer_thread(self):
        while True:
            block = self.queue.get()
            if block is None:
                break
            self.file.write(block)

        self.file.close()
        self.file = None


    def stop(self):
        self.stream.stop()
        self.stream.close()
        self.stream = None
        self.queue.put(None)
        self.writer_thread.join()
        self.writer_thread = None
        self.queue = None
        self.is_recording = False


class RecordingController:

    def __init__(self, clip_repo: ClipRepo):
        self.engine = RecordingEngine()
        self.current_project = None
        self.current_track = None
        self.clip_repo = clip_repo

    def start_recording(self, project, track):
        self.current_project = project
        self.current_track = track
        self.engine.start(self.current_project.name, self.current_track.name)

    def stop_recording(self, session):
        print("stop_recording called")
        self.engine.stop()
        print(self.engine.created_at)
        self.clip_repo.create_clip(
            self.current_project,
            self.current_track,
            self.engine.created_at,
            session
        )
        self.current_project = None
        self.current_track = None



if __name__ == "__main__":
    list_input_devices()
