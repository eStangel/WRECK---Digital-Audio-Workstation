import sounddevice as sd
import soundfile as sf
import queue
import threading

from db import models
from services import get_clip_file

DEFAULT_BLOCKSIZE = 512
DEFAULT_BUFFERSIZE = 20
DEFAULT_DEVICE = None


def select_output_device(device_identifier=None):
    """Select and validate an output device."""
    devices = sd.query_devices()
    if isinstance(device_identifier, int):          # int  --> device index
        return device_identifier
    elif isinstance(device_identifier, str):        # str  --> substring match
        for index, device in enumerate(devices):
            if device_identifier.lower() in device["name"].lower():
                return index
    else:
        return None                                 # None --> system default


def list_output_devices():
    devices = sd.query_devices()
    print(f" Available audio devices:\n{devices}")


class AudioPlaybackEngine:

    def __init__(
            self,
            blocksize=DEFAULT_BLOCKSIZE,
            buffersize=DEFAULT_BUFFERSIZE,
            device=DEFAULT_DEVICE
    ):
        self.blocksize = blocksize
        self.buffersize = buffersize
        self.device = device
        self.queue = queue.Queue(maxsize=buffersize)
        self.finished_event = threading.Event()
        self.stream = None
        self.file = None
        self.is_playing = False
        self.file_thread = None


    def _callback(self, outdata, frames, _time, status):
        """Runs in audio thread. Fills audio buffer."""
        assert frames == self.blocksize

        if status.output_underflow:
            print("Output underflow!")
            raise sd.CallbackAbort

        try:
            data = self.queue.get_nowait()
        except queue.Empty:
            raise sd.CallbackAbort

        # If end of file detected, fill remaining samples with silence
        if len(data) < len(outdata):
            outdata[:len(data)] = data
            outdata[len(data):].fill(0)
            raise sd.CallbackStop

        # Copy block in output buffer
        outdata[:] = data


    def start(self, filename):
        """Called by API router. Starts playback of a file."""
        # Prevent double playback
        if self.is_playing:
            raise RuntimeError("Playback already running")

        # Open sound file
        self.file = sf.SoundFile(filename)

        # Pre-fill buffer
        for _ in range(self.buffersize):
            data = self.file.read(self.blocksize, always_2d=True)
            if not len(data):
                break
            self.queue.put_nowait(data)

        self.stream = sd.OutputStream(
            samplerate=self.file.samplerate,
            blocksize=self.blocksize,
            channels=self.file.channels,
            device=self.device,
            callback=self._callback,
            finished_callback=self.finished_event.set
        )

        self.stream.start()
        self.is_playing = True

        # A separate thread reads from disk,
        # daemon=True so it does not prevent the program from exiting
        self.file_thread = threading.Thread(
            target=self._file_reader_thread,
            daemon=True
        )
        self.file_thread.start()


    def _file_reader_thread(self):
        """File reader thread. Runs in background."""
        # Calculate safe timeout to avoid thread to never exist
        timeout = self.blocksize * self.buffersize / self.file.samplerate

        while self.is_playing:
            # Read next block from disc
            data = self.file.read(self.blocksize, always_2d=True)
            if not len(data):
                break

            # Put block into queue, block if full
            try:
                self.queue.put(data, timeout=timeout)

            except queue.Full:
                # If playback is stopped before end of file, break to exit cleanly
                if not self.is_playing:
                    break
                continue

        # Wait for callback to signal completion at end of file
        self.finished_event.wait()

        # If playback finishes at end of file, the cleanup is still triggered
        # to ensure a second playback to work
        if self.is_playing:
            self.stop()


    def stop(self):
        """Called by API router. Stops playback."""
        if not self.is_playing:
            return
        # Stop file reader loop
        self.is_playing = False
        # Stop audio device
        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None
        # Only pause this thread if it's not running itself to prevent deadlock
        if self.file_thread and self.file_thread is not threading.current_thread():
            self.file_thread.join()
        self.file_thread = None
        # Close file
        if self.file:
            self.file.close()
        # Clear remaining buffer blocks
        self.queue = queue.Queue(maxsize=self.buffersize)
        # Reset event for next playback
        self.finished_event.clear()
        # Reset internal state
        self.stream = None
        self.file = None


class PlaybackController:

    def __init__(self):
        self.playback_engine = AudioPlaybackEngine()

    def play_clip(self, project_name: str, track_name: str, clip: models.Clip) -> None:
        clip_file = get_clip_file(project_name, track_name, clip)
        self.playback_engine.start(clip_file)

    def stop_playback(self) -> None:
        self.playback_engine.stop()


if __name__ == "__main__":
    list_output_devices()
