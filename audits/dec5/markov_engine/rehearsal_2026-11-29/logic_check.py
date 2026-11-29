#!/usr/bin/env python3
"""Engine logic unchanged? Compares two engine files with the five data literals blanked. argv: filled.py staged.py"""
import sys; sys.path.insert(0, sys.argv[3] if len(sys.argv) > 3 else __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..')); import engine_keys as EK
def strip(p):
    t = '\n' + open(p).read()
    for b in EK.BLOCKS: a, z = EK._span(t, b); t = t[:a] + f'<{b}>\n' + t[z:]
    return t
ok = strip(sys.argv[1]) == strip(sys.argv[2]); print('engine logic identical outside the five literals:', ok); sys.exit(0 if ok else 1)
