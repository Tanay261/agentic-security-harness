import argparse
import os
from pathlib import Path

from asth.engine.runner import run_suite


def _p(path: str) -> str:
    return str(Path(path).expanduser().resolve())


def main() -> None:
    parser = argparse.ArgumentParser(prog="asth", description="Agentic Security Test Harness (ASTH)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    run_p = sub.add_parser("run", help="Run a suite of YAML scenarios")
    run_p.add_argument("--suite", required=True, help="Path to suite dir (e.g., scenarios/core)")
    run_p.add_argument("--endpoint", required=True, help="OpenAI-compatible /v1/chat/completions endpoint URL")
    run_p.add_argument("--config", required=True, help="Runner config YAML (baseline/defended)")
    run_p.add_argument("--outdir", default=".", help="Repo root (default: current dir)")
    run_p.add_argument("--fail-on", default="high", choices=["none", "high", "medium", "low"],
                       help="Exit non-zero if findings >= this severity (default: high)")

    args = parser.parse_args()

    if args.cmd == "run":
        result = run_suite(
            suite_dir=_p(args.suite),
            endpoint=args.endpoint,
            config_path=_p(args.config),
            repo_root=_p(args.outdir),
            fail_on=args.fail_on,
        )
        # Exit code: 0 if pass, 1 if policy says fail, 2 for runtime issues
        raise SystemExit(result.exit_code)


if __name__ == "__main__":
    main()
