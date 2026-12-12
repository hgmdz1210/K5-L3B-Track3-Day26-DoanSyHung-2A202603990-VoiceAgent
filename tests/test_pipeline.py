"""Smoke test phần Pipecat: dựng service và context mà không cần mạng hay mic.

Fail ở đây thường do (1) đổi provider mà chưa cập nhật services.py, hoặc
(2) nâng version Pipecat làm đổi API.
"""

from __future__ import annotations

import pytest

from voice_agent.config import load_config
from voice_agent.prompts import build_system_prompt
from voice_agent.services import build_llm, build_stt, build_tts, build_vad
from voice_agent.tools import SEARCH_KNOWLEDGE, knowledge_tool_schema, make_knowledge_handler


def test_bot_module_imports():
    import voice_agent.bot as bot

    assert callable(bot.bot)


@pytest.mark.parametrize(
    ("overrides", "stt_cls", "llm_cls", "tts_cls"),
    [
        ({}, "OpenAISTTService", "OpenAILLMService", "OpenAIRealtimeTTSService"),
        (
            {
                "LLM_PROVIDER": "anthropic",
                "ANTHROPIC_API_KEY": "sk-ant-test",
                "STT_PROVIDER": "deepgram",
                "DEEPGRAM_API_KEY": "dg-test",
                "STT_MODEL": "",
                "TTS_PROVIDER": "cartesia",
                "CARTESIA_API_KEY": "ck-test",
                "TTS_MODEL": "",
                "TTS_VOICE": "71a7ad14-091c-4e8e-a314-022ece01c121",
            },
            "DeepgramSTTService",
            "AnthropicLLMService",
            "CartesiaTTSService",
        ),
    ],
)
def test_service_factory(base_env, overrides, stt_cls, llm_cls, tts_cls):
    cfg = load_config({**base_env, **overrides})
    cfg.validate()
    assert type(build_stt(cfg)).__name__ == stt_cls
    assert type(build_llm(cfg, build_system_prompt(cfg))).__name__ == llm_cls
    assert type(build_tts(cfg)).__name__ == tts_cls
    assert build_vad(cfg) is not None


def test_openai_compatible_base_url(base_env):
    cfg = load_config({**base_env, "LLM_BASE_URL": "http://localhost:11434/v1"})
    llm = build_llm(cfg, "x")
    assert "localhost:11434" in str(llm._client.base_url)


def _openai_request(cfg):
    """Tham số thật mà Pipecat sẽ gửi lên Chat Completions (không gọi mạng)."""
    return build_llm(cfg, "x").build_chat_completion_params({"messages": []})


def test_openai_llm_sends_max_completion_tokens_not_max_tokens(base_env):
    # gpt-5.x / gpt-6.x từ chối max_tokens (HTTP 400); gpt-4.1 nhận cả hai.
    params = _openai_request(load_config({**base_env, "LLM_MAX_TOKENS": "200"}))
    assert params["max_completion_tokens"] == 200
    assert not isinstance(params.get("max_tokens"), int)
    assert "reasoning_effort" not in params


def test_openai_llm_passes_reasoning_effort(base_env):
    cfg = load_config({**base_env, "LLM_MODEL": "gpt-5.5", "LLM_REASONING_EFFORT": "none"})
    params = _openai_request(cfg)
    assert params["model"] == "gpt-5.5"
    assert params["reasoning_effort"] == "none"
    assert params["temperature"] == cfg.llm_temperature


def test_tool_registers_on_llm(base_env):
    from voice_agent.knowledge import KnowledgeBase

    cfg = load_config(base_env)
    llm = build_llm(cfg, "x")
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    llm.register_function(SEARCH_KNOWLEDGE, make_knowledge_handler(kb, cfg))
    assert llm.has_function(SEARCH_KNOWLEDGE)
    assert knowledge_tool_schema().name == SEARCH_KNOWLEDGE


async def test_tool_handler_returns_result(base_env):
    from voice_agent.knowledge import KnowledgeBase

    cfg = load_config(base_env)
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    captured = {}

    class Params:
        arguments = {"query": "câu hỏi"}

        @staticmethod
        async def result_callback(result):
            captured.update(result)

    await make_knowledge_handler(kb, cfg)(Params())
    assert captured["found"] is True


def test_system_prompt_enforces_voice_and_grounding(base_env):
    prompt = build_system_prompt(load_config({**base_env, "AGENT_NAME": "Mai"}))
    assert "Mai" in prompt
    assert SEARCH_KNOWLEDGE in prompt
    assert "markdown" in prompt


async def test_tool_handler_does_not_block_event_loop(base_env):
    """KB embedding gọi API đồng bộ; handler không được làm đứng pipeline âm thanh."""
    import asyncio
    import time

    class SlowKB:
        def search(self, query, top_k=3, min_score=0.0):
            time.sleep(0.3)  # như một lần gọi API embedding
            return []

    ticks = 0

    async def audio_loop():
        nonlocal ticks
        while True:
            await asyncio.sleep(0.05)
            ticks += 1

    class Params:
        arguments = {"query": "x"}

        @staticmethod
        async def result_callback(result):
            pass

    task = asyncio.create_task(audio_loop())
    await make_knowledge_handler(SlowKB(), load_config(base_env))(Params())
    task.cancel()
    assert ticks >= 3


def test_stt_prompt_is_sent_to_openai_stt(base_env):
    # Prompt ngữ cảnh tiếng Việt giúp STT không "bịa" sang tiếng Thái/Lào với đoạn âm thanh ngắn.
    prompt = "Hỏi đáp tiếng Việt về VNeID, căn cước, tạm trú."
    stt = build_stt(load_config({**base_env, "STT_PROMPT": prompt}))
    assert stt._settings.prompt == prompt


def test_stt_prompt_omitted_when_empty(base_env):
    # Hành vi cũ giữ nguyên: không đặt STT_PROMPT thì không gửi prompt.
    assert build_stt(load_config(base_env))._settings.prompt is None
