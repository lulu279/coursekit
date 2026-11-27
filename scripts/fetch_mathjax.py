#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""下载并校验 MathJax 引擎（供 CI 与本地构建使用）。"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from coursekit import assets  # noqa: E402


def main():
    path = assets.ensure()
    print("MathJax ready: %s" % path)


if __name__ == "__main__":
    main()
