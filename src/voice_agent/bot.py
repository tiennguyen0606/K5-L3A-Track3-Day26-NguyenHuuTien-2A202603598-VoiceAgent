"""Voice agent hỏi đáp — pipeline Pipecat.

    Mic ─► transport.input ─► STT ─► user aggregator ─► LLM (+tool search_knowledge)
         ─► TTS ─► transport.output ─► Loa
                                   └─► assistant aggregator (lưu lịch sử hội thoại)

Gemini Live thay ba tầng STT, LLM và TTS khi có GEMINI_LIVE_MODEL.

Chạy:  voice-agent run      (hoặc: python -m voice_agent.bot)
Mở:    http://localhost:7860/client
"""

from __future__ import annotations

import os
import uuid

from loguru import logger
from pipecat.adapters.llm.schemas.tools_schema import ToolsSchema
from pipecat.frames.frames import LLMRunFrame, TTSSpeakFrame
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineParams, PipelineWorker
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair,
    LLMUserAggregatorParams,
)
from pipecat.runner.types import RunnerArguments
from pipecat.runner.utils import create_transport
from pipecat.transports.base_transport import BaseTransport, TransportParams
from pipecat.turns.user_mute.always_user_mute_strategy import AlwaysUserMuteStrategy
from pipecat.workers.runner import WorkerRunner

from .config import AgentConfig, load_config
from .knowledge import KnowledgeBase
from .latency import LatencyObserver
from .prompts import build_system_prompt
from .services import build_llm, build_stt, build_tts, build_vad
from .tools import SEARCH_KNOWLEDGE, knowledge_tool_schema, make_knowledge_handler
from .transcript import TranscriptLogger


def build_conversation(cfg: AgentConfig, kb: KnowledgeBase):
    """Dùng chung schema và handler cho Gemini Live và cascade."""
    tools = ToolsSchema(standard_tools=[knowledge_tool_schema()])
    turns = None
    if cfg.live_model:
        from pipecat.services.google.gemini_live.llm import GeminiLiveLLMService, GeminiVADParams
        from pipecat.turns.user_stop.speech_timeout_user_turn_stop_strategy import (
            SpeechTimeoutUserTurnStopStrategy,
        )
        from pipecat.turns.user_turn_strategies import UserTurnStrategies

        turns = UserTurnStrategies(
            stop=[SpeechTimeoutUserTurnStopStrategy(user_speech_timeout=0.0)]
        )
        llm = GeminiLiveLLMService(
            api_key=cfg.api_key("gemini"),
            tools=tools,
            settings=GeminiLiveLLMService.Settings(
                model=cfg.live_model,
                voice="Kore",
                system_instruction=build_system_prompt(cfg)
                + "\nKhi đúng chủ đề, tra cứu bằng nguyên tiêu đề dưới đây. "
                "Nếu có nhiều ý, gọi riêng từng ý. Ngoài phạm vi giữ nguyên câu hỏi. "
                "Tiêu đề chỉ giúp chọn truy vấn, phải lấy câu trả lời từ công cụ.\n"
                + "\n".join(entry.question for entry in kb.entries),
                vad=GeminiVADParams(disabled=True),
            ),
        )
    else:
        llm = build_llm(cfg, build_system_prompt(cfg))
    llm.register_function(SEARCH_KNOWLEDGE, make_knowledge_handler(kb, cfg))

    context = LLMContext() if cfg.live_model else LLMContext(tools=tools)
    return llm, context, turns


async def run_bot(transport: BaseTransport, runner_args: RunnerArguments, cfg: AgentConfig):
    session_id = uuid.uuid4().hex[:8]
    transcript = TranscriptLogger(session_id)
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    logger.info("Session {} | KB {} mục | {}", session_id, len(kb), cfg.summary())

    llm, context, turns = build_conversation(cfg, kb)
    user_aggregator, assistant_aggregator = LLMContextAggregatorPair(
        context,
        user_params=LLMUserAggregatorParams(
            vad_analyzer=build_vad(cfg),
            user_turn_strategies=turns,
            # Không cho chen ngang: tắt mic phía agent trong lúc bot đang nói.
            user_mute_strategies=[] if cfg.allow_interruptions else [AlwaysUserMuteStrategy()],
        ),
    )

    conversation = [user_aggregator, llm]
    if not cfg.live_model:
        conversation = [build_stt(cfg), *conversation, build_tts(cfg)]
    pipeline = Pipeline(
        [transport.input(), *conversation, transport.output(), assistant_aggregator]
    )

    worker = PipelineWorker(
        pipeline,
        # enable_metrics: log TTFB/processing time của STT, LLM, TTS -> dùng cho bảng latency.
        observers=[LatencyObserver(transcript)],
        params=PipelineParams(enable_metrics=True, enable_usage_metrics=True),
    )
    runner = WorkerRunner(handle_sigint=runner_args.handle_sigint)
    await runner.add_workers(worker)

    @user_aggregator.event_handler("on_user_turn_message_added")
    async def on_user_turn_message_added(aggregator, message):
        transcript.write("user", message.content)

    @assistant_aggregator.event_handler("on_assistant_turn_stopped")
    async def on_assistant_turn_stopped(aggregator, message):
        transcript.write("assistant", message.content, interrupted=message.interrupted)

    @worker.rtvi.event_handler("on_client_ready")
    async def on_client_ready(rtvi):
        if cfg.live_model:
            context.add_message(
                {"role": "user", "content": "Hãy chào bằng câu này: " + cfg.greeting}
            )
            await worker.queue_frames([LLMRunFrame()])
        elif cfg.greeting:
            context.add_message({"role": "assistant", "content": cfg.greeting})
            transcript.write("assistant", cfg.greeting, greeting=True)
            await worker.queue_frames([TTSSpeakFrame(cfg.greeting)])
        else:
            context.add_message(
                {"role": "developer", "content": "Hãy chào và giới thiệu bản thân trong một câu."}
            )
            await worker.queue_frames([LLMRunFrame()])

    @transport.event_handler("on_client_connected")
    async def on_client_connected(transport, client):
        logger.info("Client connected")

    @transport.event_handler("on_client_disconnected")
    async def on_client_disconnected(transport, client):
        logger.info("Client disconnected — transcript: {}", transcript.path)
        await runner.cancel()

    await runner.run()


async def bot(runner_args: RunnerArguments):
    """Entry point mà Pipecat runner gọi cho mỗi phiên kết nối."""
    cfg = load_config()
    cfg.validate()
    transport_params = {
        "webrtc": lambda: TransportParams(audio_in_enabled=True, audio_out_enabled=True),
    }
    transport = await create_transport(runner_args, transport_params)
    await run_bot(transport, runner_args, cfg)


if __name__ == "__main__":
    # Pipecat runner nạp .env với override=True khi import, làm mất biến đặt trên dòng lệnh
    # (vd: KNOWLEDGE_PATH=... voice-agent run). Khôi phục để biến shell luôn được ưu tiên.
    shell_env = dict(os.environ)
    from pipecat.runner.run import main

    os.environ.update(shell_env)
    main()
