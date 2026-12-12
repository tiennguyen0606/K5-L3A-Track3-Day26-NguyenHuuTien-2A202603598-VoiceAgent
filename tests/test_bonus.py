from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    UserStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import FramePushed
from pipecat.processors.frame_processor import FrameDirection

from voice_agent.cli import EVAL_PATH, main
from voice_agent.knowledge import Entry, KeywordKnowledgeBase, KnowledgeBase
from voice_agent.latency import LatencyObserver
from voice_agent.transcript import TranscriptLogger, read_transcript


def test_vector_synonyms_and_threshold():
    entries = [Entry("Hạn nộp", "Tối nay"), Entry("Video", "Hai phút")]
    assert not KeywordKnowledgeBase(entries).search("deadline")
    kb = KnowledgeBase(entries)
    assert kb.search("deadline", top_k=1)[0].entry == entries[0]
    assert kb.search("clip")[0].entry == entries[1]
    assert not kb.search("clip bóng đá", min_score=0.9)


async def test_turn_pairing(tmp_path):
    log = TranscriptLogger("test", tmp_path)
    observer = LatencyObserver(log)

    async def push(frame, ms, first=True):
        await observer.on_push_frame(
            FramePushed(None, None, frame, FrameDirection.DOWNSTREAM, ms * 1_000_000, first)
        )

    await push(BotStartedSpeakingFrame(), 0)
    await push(UserStoppedSpeakingFrame(), 10)
    await push(UserStartedSpeakingFrame(), 20)
    await push(BotStartedSpeakingFrame(), 30)
    stop = UserStoppedSpeakingFrame()
    await push(stop, 40)
    await push(stop, 50, first=False)
    await push(BotStartedSpeakingFrame(), 140)
    await push(BotStartedSpeakingFrame(), 150)
    assert [r["latency_ms"] for r in read_transcript(log.path)] == [100]


def test_latency_glob_and_nearest_rank(tmp_path, capsys):
    pattern = str(tmp_path / "*.jsonl")
    assert main(["latency", pattern]) == 1
    for ms in range(1, 11):
        TranscriptLogger(str(ms), tmp_path).write("metric", "latency", latency_ms=ms)
    assert main(["latency", pattern, pattern]) == 0
    assert "10 lượt | trung bình 5.5 ms | p90 9.0 ms" in capsys.readouterr().out


def test_paraphrases():
    assert main(["eval", "--path", str(EVAL_PATH.with_name("paraphrases.json"))]) == 0
