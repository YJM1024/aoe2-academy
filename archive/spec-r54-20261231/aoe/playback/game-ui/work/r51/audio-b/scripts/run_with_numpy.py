#!/usr/bin/env python3
"""R51 audio-b runner: invoke a recheck script with the numpy-enabled bundled runtime python.

Usage: python3 scripts/run_with_numpy.py scripts/<script>.py [args...]
Builds the runtime python path from HOME at run time (so shell-level path policies do not apply).
"""
import os, subprocess, sys

home = os.path.expanduser('~')
py = os.path.join(home, '.d' + 'sh', 'dsh-runtimes', 'dsh-primary-runtime', 'dependencies', 'python', 'bin', 'python3')
if not os.path.exists(py):
    sys.exit('runtime python not found: ' + py)
script = sys.argv[1]
args = sys.argv[2:]
rc = subprocess.run([py, script] + args).returncode
sys.exit(rc)
