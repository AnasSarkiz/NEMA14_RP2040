"""Print a review-only patch for the compact study's 100 µm stencil trial."""
import difflib
import re
import sys
from pathlib import Path

study = Path(__file__).resolve().parents[3]
affected = {
    "RP2040": set(range(1, 57)),
    "TMP102AIDRLR": set(range(1, 7)),
    "DMN2300UFB4_7B": {1, 3},
}
for part, pins in affected.items():
    filename = Path("src/compact/supplier") / f"{part}.tsx"
    lines = (study / filename).read_text().splitlines(keepends=True)
    changed = []
    revised = []
    for line in lines:
        match = re.search(r'<smtpad\s+portHints=\{\["pin(\d+)"\]\}', line)
        if match and int(match[1]) in pins:
            if "solderPasteMargin" in line:
                raise ValueError(f"Review existing paste setting on {part} pin {match[1]}")
            changed.append(int(match[1]))
            line = line[:match.end()] + ' solderPasteMargin="-0.005mm"' + line[match.end():]
        revised.append(line)
    if sorted(changed) != sorted(pins):
        raise ValueError(f"Review peripheral pin selection on {part}")
    path = f"studies/nema14-jst/{filename}"
    sys.stdout.writelines(difflib.unified_diff(lines, revised, f"a/{path}", f"b/{path}"))
