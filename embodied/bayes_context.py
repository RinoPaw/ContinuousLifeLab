"""Reuse existing primitives reference rather than duplicate it."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from primitives.bayes_context import ST,matrices,hmm_advance
