"""Run several seeds of the 2x2 sweep as a dependency queue on a few GPU workers.

Same jobs and arguments as scripts/run_2x2.sh + scripts/eval_2x2.sh, but a job starts as soon as
its inputs exist and a worker is free, instead of one cell after another:

    A_s, C_s (backbones)  ->  B_s (needs A_s), D_s (needs C_s)  ->  eval_s (needs B_s and D_s)

Training goes through scripts/keep_running.sh (resume after crashes or stalls), so re-running this
script picks up where it stopped: finished runs are skipped, interrupted ones resume. A backbone that
is already training elsewhere (e.g. started by hand) is waited for, not started twice.
After each eval the analysis is refreshed. Run from the repo root, e.g.

    nohup python scripts/sweep_queue.py --config configs/pilot_slots.yaml --out runs_slots \
        --results results_slots --seeds 0 1 2 --penalty 0.05 > logs/sweep_queue.out 2>&1 &
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

import torch
import yaml

ROUTER_LR = 0.0003  # as in scripts/run_2x2.sh (ROUTER_STEPS default 5000 there too)


def log(msg: str) -> None:
    print(f"{time.strftime('%F %T')} {msg}", flush=True)


def ckpt_step(run: Path) -> int:
    try:
        return int(torch.load(run / "ckpt.pt", map_location="cpu", weights_only=False)["step"])
    except Exception:
        return 0


def busy(run: Path) -> bool:
    """A training process (started by this queue or by hand) is writing to this run directory."""
    out = subprocess.run(["pgrep", "-f", f"mhc_adaptive_depth.train.*--out {run}( |$)"],
                         capture_output=True, text=True).stdout.split()
    return any(pid != str(os.getpid()) for pid in out)


class Job:
    def __init__(self, name, cmd, deps, done, run=None, env=None):
        self.name, self.cmd, self.deps, self.done, self.run, self.env = name, cmd, deps, done, run, env
        self.proc = None


def build_jobs(a) -> list[Job]:
    cfg = yaml.safe_load(Path(a.config).read_text())
    steps = cfg.get("train", {}).get("steps", 2000)
    out, res, P = Path(a.out), Path(a.results), a.penalty
    train = ["bash", "scripts/keep_running.sh", "--retries", "3", "--", "--config", a.config]
    jobs: list[Job] = []
    for s in a.seeds:
        A, C = out / f"A_standard_s{s}", out / f"C_mhc_s{s}"
        B, D = out / f"B_standard_gated_s{s}_pen{P}", out / f"D_mhc_gated_s{s}_pen{P}"
        router = ["train.stage=router", f"train.compute_penalty={P}", f"train.steps={a.router_steps}",
                  f"train.lr={ROUTER_LR}", f"train.seed={s}", *a.router_set]
        jobs += [  # priority order: the slow mHC chain first
            Job(f"C_s{s}", train + ["--out", str(C), "--set", "model.arch=mhc", f"train.seed={s}"], [],
                lambda r=C: ckpt_step(r) >= steps, run=C),
            Job(f"A_s{s}", train + ["--out", str(A), "--set", "model.arch=standard", f"train.seed={s}"], [],
                lambda r=A: ckpt_step(r) >= steps, run=A),
            Job(f"D_s{s}", train + ["--out", str(D), "--init-from", str(C / "ckpt.pt"), "--set", "model.arch=mhc",
                                    *router], [f"C_s{s}"], lambda r=D: ckpt_step(r) >= a.router_steps, run=D),
            Job(f"B_s{s}", train + ["--out", str(B), "--init-from", str(A / "ckpt.pt"), "--set",
                                    "model.arch=standard", *router], [f"A_s{s}"],
                lambda r=B: ckpt_step(r) >= a.router_steps, run=B),
            Job(f"eval_s{s}", ["bash", "scripts/eval_2x2.sh"], [f"B_s{s}", f"D_s{s}"],
                lambda s=s: (res / f"D_s{s}_pen{P}_soft.json").exists() and (res / f"B_s{s}_pen{P}_soft.json").exists(),
                env={"SEED": str(s), "PENALTY": str(P), "OUT": str(out), "RES": str(res)}),
        ]
    return jobs


def analyze(a) -> None:
    files = sorted(str(p) for p in Path(a.results).glob("*.json"))
    if files:
        subprocess.run([sys.executable, "-m", "mhc_adaptive_depth.analyze", *files, "--out",
                        str(Path(a.results) / "analysis"), "--budgets", *map(str, a.budgets)])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--results", required=True)
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--penalty", type=float, default=0.05)
    ap.add_argument("--router-set", nargs="*", default=[], metavar="SECTION.KEY=VALUE",
                    help="extra overrides for the router runs B and D (same for both), e.g. train.gate_mode=ste")
    ap.add_argument("--router-steps", type=int, default=5000, help="as ROUTER_STEPS in run_2x2.sh")
    ap.add_argument("--workers", type=int, default=2, help="concurrent GPU jobs (2 fit on an 8 GB card)")
    ap.add_argument("--logs", default="logs", help="directory for the per-job logs")
    ap.add_argument("--budgets", type=float, nargs="+", default=[0.5, 0.6, 0.7, 0.8, 0.9])
    a = ap.parse_args()
    Path(a.logs).mkdir(parents=True, exist_ok=True)
    jobs = build_jobs(a)
    by_name = {j.name: j for j in jobs}
    finished = {j.name for j in jobs if j.done()}
    log(f"queue: {len(jobs)} jobs, already done: {sorted(finished) or 'none'}")

    while len(finished) < len(jobs):
        for j in jobs:  # collect finished processes
            if j.proc is not None and j.proc.poll() is not None:
                code, j.proc = j.proc.returncode, None
                if j.done():
                    finished.add(j.name)
                    log(f"done: {j.name}")
                    if j.name.startswith("eval_"):
                        analyze(a)
                else:
                    log(f"FAILED: {j.name} (exit {code}); dependents will wait. See {a.logs}/queue_{j.name}.out")
            elif j.proc is None and j.name not in finished and j.done():
                finished.add(j.name)  # finished by a process started outside the queue
                log(f"done (external): {j.name}")
        running = [j for j in jobs if j.proc is not None]
        external = [j for j in jobs if j.proc is None and j.name not in finished and j.run is not None and busy(j.run)]
        free = a.workers - len(running) - len(external)
        for j in jobs:
            if free <= 0:
                break
            if j.name in finished or j.proc is not None or j in external:
                continue
            if all(d in finished for d in j.deps):
                env = {**os.environ, **(j.env or {})}
                j.proc = subprocess.Popen(j.cmd, env=env, stdout=open(f"{a.logs}/queue_{j.name}.out", "a"),
                                          stderr=subprocess.STDOUT)
                log(f"start: {j.name} (pid {j.proc.pid})")
                free -= 1
        if len(finished) == len(jobs):
            break
        running = [j for j in jobs if j.proc is not None]  # recount: jobs may have just started
        if running or external or any(j.proc is None and j.name not in finished and
                                      all(d in finished for d in j.deps) for j in jobs):
            time.sleep(30)
        else:
            log("nothing runnable: a job failed and its dependents cannot start")
            break
    log(f"queue finished: {sorted(finished)}")


if __name__ == "__main__":
    main()
