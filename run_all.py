"""Повторить эксперименты в отдельном каталоге runs/variant-N."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(script, *args, log=None):
    cmd = [sys.executable, "-X", "utf8", script, *map(str, args)]
    env = dict(os.environ, MPLBACKEND="Agg", PYTHONIOENCODING="utf-8")
    print(" ".join(cmd), flush=True)
    if log is None:
        subprocess.run(cmd, cwd=ROOT, env=env, check=True)
    else:
        with log.open("w", encoding="utf-8") as file:
            subprocess.run(cmd, cwd=ROOT, env=env, stdout=file, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", type=int, default=17)
    variant = parser.parse_args().variant
    base = ROOT / "runs" / f"variant-{variant}"
    data = base / "data"
    for subset in ("pairs", "logs", "embeddings"):
        run(
            "scripts/generate_data.py",
            "--variant",
            variant,
            "--only",
            subset,
            "--out",
            data,
        )
    for script, extra in [
        ("8Lab/lab08-hash-table-starter.py", ["--pairs", data / "pairs_keys.txt"]),
        ("Case1/dz01_verification.py", []),
        ("Case2/dz02_bst_height.py", []),
        (
            "Case3/dz03-log-anomalies-starter.py",
            [
                "--log",
                data / "logs_events.csv",
                "--answers",
                data / "logs_answers.json",
            ],
        ),
        ("Case4/dz04-semantic-matching-starter.py", ["--data", data]),
    ]:
        dest = base / Path(script).parent
        dest.mkdir(exist_ok=True, parents=True)
        run(script, "--variant", variant, "--out", dest, *extra, log=dest / "run.log")
    print(f"Протоколы и графики находятся в {base}")


if __name__ == "__main__":
    main()
