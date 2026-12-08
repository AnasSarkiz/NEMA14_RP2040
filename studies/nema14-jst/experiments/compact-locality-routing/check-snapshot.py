"""Bind the fresh hosted board and copper check to the locally plotted release-review measurements."""
import hashlib
import json
import sys
from pathlib import Path

board, native, reviewed = map(Path, sys.argv[1:])
result, reference = [json.loads(f.read_text()) for f in (native, reviewed)]
assert hashlib.sha256(board.read_bytes()).hexdigest() == result["input_sha256"] == reference["board_sha256"]
assert result["geometric_clearance_pass"] and result["endpoint_coverage_pass"]
assert sorted(row["net"] for row in result["disconnected_nets"]) == reference["open_nets"]
print(f"Verified the plotted board fingerprint and {reference['connected_nets']} physically connected nets.")
