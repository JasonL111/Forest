"""Main-loop driven mic lifecycle. Only an explicitly supplied local provider can transcribe."""
from threading import Event, Thread

from .. import mic


class Voice:
    """All UI traffic is dispatched through the GTK main loop.

    A Recording calls its end handler only after closing the stream.
    Never start transcribing sooner. Cancellation invalidates queued results;
    an in-flight transcriber releases and wipes its own audio view on exit.
    """

    def __init__(self, dispatch, changed, received, *, factory=mic.Recording):
        self.dispatch, self.changed, self.received = dispatch, changed, received
        self.factory = factory
        self.recording = None
        self.cancelled = self.closed = None
        self.stop_token = None
        self.transcriber = None
        self.finishing = self.running = False

    @property
    def busy(self):
        return self.recording is not None

    def start(self, transcriber):
        if self.busy or self.running or transcriber is None:
            return
        cancelled, closed = Event(), Event()

        def ended(error):
            # Recording has already closed the device. A closing window may
            # never pump the UI queue again, so wipe here on cancellation.
            closed.set()
            if cancelled.is_set():
                rec.wipe()
            self.dispatch(self._ended, rec, error)

        try:
            rec = self.factory(on_end=ended)
            self.cancelled, self.closed = cancelled, closed
            self.recording, self.transcriber = rec, transcriber
            self.running = True
            rec.start()
        except Exception:
            self.running = False
            self.cancel()
            self.changed("mic_error")
        else:
            self.changed("listening")

    def finish(self):
        if self.recording is not None and self.running and not self.finishing:
            self.finishing = True
            self.recording.stop(wait=False)
            self.changed("ending")

    def cancel(self):
        rec = self.recording
        token = self.stop_token
        self.recording = self.stop_token = self.transcriber = None
        self.finishing = False
        if token:
            token.set()
        elif rec:
            self.cancelled.set()
            # Do not report cancellation or return from lock while a normal
            # read is draining. Recording.stop bounds the join for lost devices.
            if self.running and not self.closed.is_set():
                rec.stop(wait=True)
            if self.closed.is_set() or not self.running:
                rec.wipe()

    def _ended(self, rec, error):
        self.running = False
        if rec is not self.recording:
            rec.wipe()
            return
        if error or rec.seconds < 0.3:
            self.cancel()
            self.changed("mic_error" if error else "no_audio")
            return
        token = self.stop_token = Event()
        transcriber = self.transcriber
        self.changed("transcribing")

        def work():
            result = ""
            failed = False
            try:
                with rec.audio() as audio:
                    result = transcriber.transcribe(audio, token.is_set)
            except Exception:
                failed = True
            finally:
                rec.wipe()
            self.dispatch(self._finished, token, result, failed)

        Thread(target=work, daemon=True).start()

    def _finished(self, token, result, failed):
        if token is not self.stop_token:
            return
        self.recording = self.stop_token = self.transcriber = None
        self.finishing = False
        if result and not failed:
            self.received(result)
        self.changed("failed" if failed else "inserted" if result else "no_text")
