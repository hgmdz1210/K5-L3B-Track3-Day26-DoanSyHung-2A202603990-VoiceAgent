"""Bonus C: đo latency mỗi lượt (thuần Python, không cần Pipecat hay mạng)."""

from __future__ import annotations

import pytest

from voice_agent.cli import main
from voice_agent.latency import LatencyTracker, latencies_from_records, percentile, summarize
from voice_agent.transcript import TranscriptLogger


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
