"""Turn latency measured at the first occurrence of each Pipecat speech event."""

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    UserStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import BaseObserver, FramePushed
from pipecat.processors.frame_processor import FrameDirection

from .transcript import TranscriptLogger


class LatencyObserver(BaseObserver):
    def __init__(self, transcript: TranscriptLogger):
        super().__init__()
        self.transcript = transcript
        self.pending_ns: int | None = None

    async def on_push_frame(self, data: FramePushed):
        if not data.first_push or data.direction != FrameDirection.DOWNSTREAM:
            return
        frame = data.frame
        events = (UserStartedSpeakingFrame, UserStoppedSpeakingFrame, BotStartedSpeakingFrame)
        if not isinstance(frame, events):
            return
        if isinstance(frame, UserStartedSpeakingFrame):
            self.pending_ns = None
        elif isinstance(frame, UserStoppedSpeakingFrame):
            self.pending_ns = data.timestamp
        elif self.pending_ns is not None:
            start, self.pending_ns = self.pending_ns, None
            if data.timestamp >= start:
                self.transcript.write(
                    "metric",
                    "latency",
                    user_stop_ns=start,
                    bot_start_ns=data.timestamp,
                    latency_ms=round((data.timestamp - start) / 1_000_000, 3),
                )
