"""Run an unchanged generated writers-room script with stream de-duplication.

Usage: python dedupe_runner.py <script.py>
"""

from __future__ import annotations

import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from stream_dedupe import install_patch  # noqa: E402


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: dedupe_runner.py <script.py>", file=sys.stderr)
        return 2
    script = str(Path(argv[1]).resolve())
    install_patch()
    sys.argv = [script]
    try:
        runpy.run_path(script, run_name="__main__")
    except SystemExit as exc:
        code = exc.code
        if code is None:
            return 0
        if isinstance(code, int):
            return code
        print(code, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
