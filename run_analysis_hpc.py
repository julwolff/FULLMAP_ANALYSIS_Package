#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HPC-compatible entry point for the shared analysis workflow.

The orchestration is intentionally shared with run_analysis.py so fixes and
workflow behaviour remain identical on local machines and HPC systems.
"""

from run_analysis import main


if __name__ == "__main__":
    raise SystemExit(main())
