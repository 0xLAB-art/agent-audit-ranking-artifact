import sys
from pathlib import Path

# Make the gauntlet package and its demo helpers importable regardless of how
# pytest is invoked (mirrors the sys.path setup in the demo scripts).
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
