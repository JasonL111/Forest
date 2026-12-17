"""Microphone input for 速记, kept in memory only.

The sound is read from PulseAudio (or PipeWire's PulseAudio service) through
libpulse-simple, straight into one bytearray that is made at full size before
recording starts, so it is never copied while it grows.  It is never written
to a file, a pipe or the log.  ``Recording.wipe()`` overwrites it with zeros;
the 速记 page calls it as soon as the text is back, and on cancel, lock,
library switch and close.

The desktop shows its own "microphone in use" indicator while the stream is
open.  The stream is open only between 听写 and 完成 or 取消.
"""

from __future__ import annotations

import ctypes
import ctypes.util
import threading
from array import array
from typing import Callable

from .i18n import tr
from .wipe import wipe

RATE = 16000
WIDTH = 2
MAX_SECONDS = 120
CHUNK = RATE * WIDTH // 10           # 100 ms per read
PA_SAMPLE_S16LE = 3
PA_STREAM_RECORD = 2


class MicError(RuntimeError):
    pass


class _SampleSpec(ctypes.Structure):
    _fields_ = [("format", ctypes.c_int), ("rate", ctypes.c_uint32), ("channels", ctypes.c_uint8)]


class _BufferAttr(ctypes.Structure):
    _fields_ = [(name, ctypes.c_uint32) for name in
                ("maxlength", "tlength", "prebuf", "minreq", "fragsize")]


class PulseSource:
    """One PulseAudio record stream: 16 kHz, mono, signed 16-bit."""

    def __init__(self, lib=None):
        if lib is None:
            name = ctypes.util.find_library("pulse-simple") or "libpulse-simple.so.0"
            try:
                lib = ctypes.CDLL(name)
            except OSError:
                raise MicError(tr("找不到 PulseAudio（libpulse-simple），用不了麦克风。")) from None
        self.lib = lib
        lib.pa_simple_new.restype = ctypes.c_void_p
        lib.pa_simple_new.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p,
                                      ctypes.c_char_p, ctypes.POINTER(_SampleSpec), ctypes.c_void_p,
                                      ctypes.POINTER(_BufferAttr), ctypes.POINTER(ctypes.c_int)]
        lib.pa_simple_read.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t,
                                       ctypes.POINTER(ctypes.c_int)]
        lib.pa_simple_free.argtypes = [ctypes.c_void_p]
        self.handle = None

    def open(self) -> None:
        spec = _SampleSpec(PA_SAMPLE_S16LE, RATE, 1)
        none = 0xFFFFFFFF
        attr = _BufferAttr(none, none, none, none, CHUNK)
        err = ctypes.c_int(0)
        self.handle = self.lib.pa_simple_new(None, b"Forest", PA_STREAM_RECORD, None, b"Dictation",
                                             ctypes.byref(spec), None, ctypes.byref(attr),
                                             ctypes.byref(err))
        if not self.handle:
            raise MicError(tr("打不开麦克风。请检查系统的声音设置里有没有可用的输入设备。"))

    def read_into(self, view) -> None:
        err = ctypes.c_int(0)
        if self.lib.pa_simple_read(self.handle, ctypes.addressof(view), ctypes.sizeof(view),
                                   ctypes.byref(err)) < 0:
            raise MicError(tr("麦克风中途断开了。"))

    def close(self) -> None:
        if self.handle:
            self.lib.pa_simple_free(self.handle)
            self.handle = None


class Recording:
    """Records on its own thread until stop(), cancel() or MAX_SECONDS."""

    def __init__(self, source=None, max_seconds: int = MAX_SECONDS,
                 on_end: Callable[[str], None] = lambda error: None):
        self.source = source if source is not None else PulseSource()
        self.buffer = bytearray(max_seconds * RATE * WIDTH)
        self.length = 0
        self.level = 0.0                  # 0..1, loudness of the last 100 ms
        self.error = ""
        self.full = False                 # stopped because MAX_SECONDS was reached
        self._stop = threading.Event()
        self._on_end = on_end
        self._thread: threading.Thread | None = None

    @property
    def seconds(self) -> float:
        return self.length / (RATE * WIDTH)

    def start(self) -> None:
        self.source.open()                # raises MicError before any thread starts
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self) -> None:
        try:
            while not self._stop.is_set():
                if self.length + CHUNK > len(self.buffer):
                    self.full = True
                    break
                view = (ctypes.c_char * CHUNK).from_buffer(self.buffer, self.length)
                try:
                    self.source.read_into(view)
                finally:
                    del view
                if self._stop.is_set():
                    break                 # cancelled while reading: keep nothing more
                samples = memoryview(self.buffer)[self.length:self.length + CHUNK].cast("h")
                try:
                    peak = max(abs(min(samples)), abs(max(samples)))
                finally:
                    samples.release()
                self.level = min(1.0, peak / 32768)
                self.length += CHUNK
        except MicError as e:
            self.error = str(e)
        except Exception:
            self.error = tr("麦克风中途断开了。")
        finally:
            try:
                self.source.close()
            finally:
                self._on_end(self.error)

    def stop(self, wait: bool = True) -> None:
        self._stop.set()
        if wait and self._thread is not None and self._thread is not threading.current_thread():
            self._thread.join(2)

    def audio(self) -> memoryview:
        """The recorded part, without copying.  Release it before wipe()."""
        return memoryview(self.buffer)[:self.length]

    def wipe(self) -> None:
        self.stop()
        wipe(self.buffer)
        self.length = 0
        self.level = 0.0

    def cancel(self) -> None:
        self.wipe()


def available() -> bool:
    """Is libpulse-simple there at all (not whether a microphone is)?"""
    return bool(ctypes.util.find_library("pulse-simple"))
