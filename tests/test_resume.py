import json

import pytest
import torch

from mhc_adaptive_depth import train
from test_model import SMALL

COMMON = ["--set", *SMALL, "train.batch_size=8", "train.warmup_steps=2", "train.log_every=1",
          "train.eval_every=3", "train.eval_examples_per_hop=4", "train.steps=6", "train.device=cpu"]


class Crash(Exception):
    pass


def crash_after_first_checkpoint(monkeypatch):
    real = train.save_checkpoint

    def save_then_crash(obj, path):
        real(obj, path)
        raise Crash

    monkeypatch.setattr(train, "save_checkpoint", save_then_crash)


@pytest.mark.parametrize("arch", ["standard", "mhc"])
def test_resume_matches_uninterrupted_run(tmp_path, monkeypatch, arch):
    args = [*COMMON, f"model.arch={arch}"]
    train.main(["--out", str(tmp_path / "full"), *args])

    with monkeypatch.context() as m:
        crash_after_first_checkpoint(m)
        with pytest.raises(Crash):
            train.main(["--out", str(tmp_path / "cut"), *args])
    assert torch.load(tmp_path / "cut/ckpt.pt", weights_only=False)["step"] == 3
    train.main(["--out", str(tmp_path / "cut"), "--resume", *args])

    full = torch.load(tmp_path / "full/ckpt.pt", weights_only=False)
    cut = torch.load(tmp_path / "cut/ckpt.pt", weights_only=False)
    assert cut["step"] == full["step"] == 6
    for k, v in full["model"].items():
        torch.testing.assert_close(cut["model"][k], v, rtol=0, atol=1e-6, msg=k)

    # The log has each training step exactly once and the same evaluations as the full run.
    def records(run):
        return [json.loads(l) for l in (tmp_path / run / "log.jsonl").read_text().splitlines()]
    steps = [r["step"] for r in records("cut") if "eval" not in r]
    assert steps == list(range(6))
    evals = lambda run: [(r["step"], r["splits"]) for r in records(run) if "eval" in r]
    assert [s for s, _ in evals("cut")] == [s for s, _ in evals("full")] == [2, 5]


def test_resume_of_finished_run_is_a_no_op_and_config_must_match(tmp_path):
    out = str(tmp_path / "run")
    train.main(["--out", out, *COMMON])
    before = (tmp_path / "run/ckpt.pt").stat().st_mtime_ns
    train.main(["--out", out, "--resume", *COMMON])
    assert (tmp_path / "run/ckpt.pt").stat().st_mtime_ns == before
    with pytest.raises(SystemExit, match="different config"):
        train.main(["--out", out, "--resume", *COMMON, "train.lr=0.01"])


def test_resume_without_checkpoint_starts_fresh_and_resets_log(tmp_path):
    out = tmp_path / "run"
    out.mkdir()
    (out / "log.jsonl").write_text('{"step": 99, "loss": 1.0}\n')  # stale log from a run that never saved
    train.main(["--out", str(out), "--resume", *COMMON])
    steps = [json.loads(l)["step"] for l in (out / "log.jsonl").read_text().splitlines()]
    assert 99 not in steps and torch.load(out / "ckpt.pt", weights_only=False)["step"] == 6


def test_resume_accepts_checkpoint_missing_a_newer_config_key(tmp_path):
    out = tmp_path / "run"
    with pytest.MonkeyPatch.context() as m:
        crash_after_first_checkpoint(m)
        with pytest.raises(Crash):
            train.main(["--out", str(out), *COMMON])
    ckpt = torch.load(out / "ckpt.pt", weights_only=False)
    del ckpt["config"]["train"]["eval_seed"]  # as if written before this key existed (default value)
    torch.save(ckpt, out / "ckpt.pt")
    train.main(["--out", str(out), "--resume", *COMMON])
    assert torch.load(out / "ckpt.pt", weights_only=False)["step"] == 6
