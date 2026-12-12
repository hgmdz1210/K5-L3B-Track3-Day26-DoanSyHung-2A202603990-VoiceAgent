from __future__ import annotations

import pytest

from voice_agent.config import ConfigError, load_config, mask_secret


def test_defaults_only_need_openai_key(base_env):
    cfg = load_config(base_env)
    cfg.validate()
    assert cfg.required_providers() == {"openai"}
    assert cfg.language == "vi"
    assert cfg.model_for("llm") == "gpt-4.1-mini"


def test_missing_key_for_selected_provider_is_reported(base_env):
    env = {**base_env, "LLM_PROVIDER": "anthropic"}
    with pytest.raises(ConfigError, match="ANTHROPIC_API_KEY"):
        load_config(env).validate()


def test_placeholder_key_counts_as_missing(base_env):
    env = {**base_env, "OPENAI_API_KEY": "sk-replace_me"}
    with pytest.raises(ConfigError, match="OPENAI_API_KEY"):
        load_config(env).validate()


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("LLM_TEMPERATURE", "5"),
        ("TTS_SPEED", "0"),
        ("VAD_STOP_SECS", "10"),
        ("VAD_CONFIDENCE", "1.5"),
        ("LLM_PROVIDER", "unknown"),
        ("STT_PROVIDER", "whisper-local"),
        ("LLM_REASONING_EFFORT", "max"),
    ],
)
def test_out_of_range_or_unknown_values_rejected(base_env, name, value):
    with pytest.raises(ConfigError, match=name):
        load_config({**base_env, name: value}).validate()


@pytest.mark.parametrize(("raw", "expected"), [("", ""), ("none", "none"), ("LOW", "low")])
def test_reasoning_effort_is_optional(base_env, raw, expected):
    cfg = load_config({**base_env, "LLM_REASONING_EFFORT": raw})
    cfg.validate()
    assert cfg.llm_reasoning_effort == expected


@pytest.mark.parametrize(("raw", "ok"), [("0", True), ("15", True), ("2", False), ("601", False)])
def test_idle_timeout_range(base_env, raw, ok):
    cfg = load_config({**base_env, "IDLE_TIMEOUT_SECS": raw})
    if ok:
        cfg.validate()
    else:
        with pytest.raises(ConfigError, match="IDLE_TIMEOUT_SECS"):
            cfg.validate()


def test_kb_backend_rejects_unknown(base_env):
    with pytest.raises(ConfigError, match="KB_BACKEND"):
        load_config({**base_env, "KB_BACKEND": "bm25"}).validate()


def test_embedding_backend_requires_openai_key(base_env):
    env = {
        **base_env,
        "KB_BACKEND": "embedding",
        "LLM_PROVIDER": "anthropic",
        "ANTHROPIC_API_KEY": "sk-ant-test",
        "STT_PROVIDER": "deepgram",
        "DEEPGRAM_API_KEY": "dg-test",
        "TTS_PROVIDER": "cartesia",
        "CARTESIA_API_KEY": "ck-test",
        "TTS_VOICE": "71a7ad14-091c-4e8e-a314-022ece01c121",
        "OPENAI_API_KEY": "",
    }
    with pytest.raises(ConfigError, match="OPENAI_API_KEY"):
        load_config(env).validate()


def test_non_numeric_value_is_a_config_error(base_env):
    with pytest.raises(ConfigError, match="LLM_MAX_TOKENS"):
        load_config({**base_env, "LLM_MAX_TOKENS": "nhiều"})


def test_all_errors_reported_together(base_env):
    env = {**base_env, "LLM_TEMPERATURE": "9", "TTS_SPEED": "9"}
    with pytest.raises(ConfigError) as exc:
        load_config(env).validate()
    assert "LLM_TEMPERATURE" in str(exc.value) and "TTS_SPEED" in str(exc.value)


def test_cartesia_requires_uuid_voice(base_env):
    env = {
        **base_env,
        "TTS_PROVIDER": "cartesia",
        "CARTESIA_API_KEY": "ck-xyz",
        "TTS_VOICE": "coral",
    }
    with pytest.raises(ConfigError, match="UUID"):
        load_config(env).validate()


@pytest.mark.parametrize(("raw", "expected"), [("false", False), ("0", False), ("true", True)])
def test_interruptions_flag(base_env, raw, expected):
    assert load_config({**base_env, "ALLOW_INTERRUPTIONS": raw}).allow_interruptions is expected


def test_summary_never_leaks_api_key(base_env):
    cfg = load_config(base_env)
    rendered = repr(cfg) + str(cfg.summary())
    assert base_env["OPENAI_API_KEY"] not in rendered
    assert mask_secret("sk-replace_me") == "<chưa đặt>"


def test_session_config_records_tuning_knobs_without_keys(base_env):
    env = {
        **base_env,
        "LLM_MODEL": "gpt-5.5",
        "LLM_REASONING_EFFORT": "none",
        "VAD_STOP_SECS": "0.6",
        "KB_BACKEND": "embedding",
    }
    cfg = load_config(env)
    snap = cfg.session_config()
    assert "gpt-5.5" in snap["llm"]
    assert "reasoning=none" in snap["llm params"]
    assert "stop_secs=0.6" in snap["vad"]
    assert snap["kb search"].startswith("embedding")
    text = repr(snap)
    assert base_env["OPENAI_API_KEY"] not in text
    assert "OPENAI_API_KEY" not in snap
