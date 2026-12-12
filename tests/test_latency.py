"""Bonus C: đo latency mỗi lượt (thuần Python, không cần Pipecat hay mạng)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from pipecat.frames.frames import BotStartedSpeakingFrame, VADUserStoppedSpeakingFrame

from voice_agent.cli import main
from voice_agent.latency import LatencyTracker, latencies_from_records, percentile, summarize
from voice_agent.latency_observer import LatencyObserver
from voice_agent.transcript import TranscriptLogger, read_transcript


def test_tracker_measures_stop_to_bot_start():
    t = LatencyTracker()
    t.user_stopped(10.0)
    assert t.bot_started(10.8) == pytest.approx(0.8)
    assert t.bot_started(11.0) is None  # đã xoá trạng thái chờ


def test_bot_start_without_user_stop_is_ignored():
    # Câu chào lúc vừa kết nối: bot nói mà người dùng chưa nói gì.
    assert LatencyTracker().bot_started(5.0) is None


def test_latest_user_stop_wins():
    # Người dùng ngập ngừng: hai lần ngừng nói trước khi bot trả lời.
    t = LatencyTracker()
    t.user_stopped(1.0)
    t.user_stopped(3.0)
    assert t.bot_started(3.5) == pytest.approx(0.5)


def test_percentile_nearest_rank():
    assert percentile([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 90) == 9
    assert percentile([0.7], 90) == 0.7


def test_summarize():
    s = summarize([1.0, 2.0, 3.0])
    assert s == {"count": 3, "mean": pytest.approx(2.0), "p90": 3.0, "max": 3.0}
    with pytest.raises(ValueError):
        summarize([])


def test_latencies_from_records_skips_other_roles():
    rows = [
        {"role": "user", "text": "hi"},
        {"role": "latency", "text": "0.900", "latency_s": 0.9},
    ]
    assert latencies_from_records(rows) == [0.9]


# ---------------------------------------------------------------- voice-agent latency
def _log_with_latencies(tmp_path, session, values):
    log = TranscriptLogger(session, log_dir=tmp_path)
    for x in values:
        log.write("latency", f"{x:.3f}", latency_s=x)
    return log


def test_cli_latency_prints_mean_and_p90(tmp_path, capsys):
    log = _log_with_latencies(tmp_path, "s1", (0.5, 1.0, 1.5))
    assert main(["latency", str(log.path)]) == 0
    assert "Số lượt: 3 | Trung bình: 1.00s | p90: 1.50s | Max: 1.50s" in capsys.readouterr().out


def test_cli_latency_expands_glob(tmp_path, capsys):
    # PowerShell không tự mở rộng dấu *, nên lệnh phải tự glob.
    for sid in ("a", "b"):
        _log_with_latencies(tmp_path, sid, (1.0,))
    assert main(["latency", str(tmp_path / "transcript-*.jsonl")]) == 0
    assert "Số lượt: 2" in capsys.readouterr().out


def test_cli_latency_without_records_fails_cleanly(tmp_path, capsys):
    log = TranscriptLogger("s2", log_dir=tmp_path)
    log.write("user", "xin chào")
    assert main(["latency", str(log.path)]) == 1
    assert "Không có dữ liệu latency" in capsys.readouterr().out


def test_cli_latency_missing_file_fails_cleanly(tmp_path, capsys):
    assert main(["latency", str(tmp_path / "khong-co.jsonl")]) == 1
    assert "Không tìm thấy" in capsys.readouterr().out


# ---------------------------------------------------------------- observer Pipecat
async def test_observer_writes_latency_record(tmp_path):
    # Ngừng nói thật = lúc VAD xác nhận (10.2) - khoảng im lặng phải chờ (0.2) = 10.0
    log = TranscriptLogger("obs", log_dir=tmp_path)
    obs = LatencyObserver(log, clock=lambda: 10.75)
    vad_stop = VADUserStoppedSpeakingFrame(stop_secs=0.2, timestamp=10.2)
    await obs.on_push_frame(SimpleNamespace(frame=vad_stop))
    await obs.on_push_frame(SimpleNamespace(frame=BotStartedSpeakingFrame()))
    assert latencies_from_records(read_transcript(log.path)) == [pytest.approx(0.75)]


async def test_observer_counts_each_frame_once(tmp_path):
    log = TranscriptLogger("dup", log_dir=tmp_path)
    ticks = iter([2.0, 3.0])
    obs = LatencyObserver(log, clock=lambda: next(ticks))
    stop = VADUserStoppedSpeakingFrame(stop_secs=0.0, timestamp=1.0)
    start = BotStartedSpeakingFrame()
    for f in (stop, stop, start, start):  # cùng frame đi qua nhiều processor
        await obs.on_push_frame(SimpleNamespace(frame=f))
    assert latencies_from_records(read_transcript(log.path)) == [pytest.approx(1.0)]


async def test_observer_ignores_greeting_without_user_turn(tmp_path):
    log = TranscriptLogger("greet", log_dir=tmp_path)
    obs = LatencyObserver(log, clock=lambda: 5.0)
    await obs.on_push_frame(SimpleNamespace(frame=BotStartedSpeakingFrame()))
    assert not log.path.exists()
