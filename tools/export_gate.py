"""ESG report export gate and SHA-256 audit handoff checksum utility."""

from __future__ import annotations

import hashlib
import json
from typing import Any, Mapping, Sequence


def validate_and_checksum_export(
    sections: Mapping[str, Any],
    required_sections: Sequence[str],
    is_partial_snapshot: bool = False,
) -> dict[str, Any]:
    """Validate required sections before export and emit a canonical SHA-256 checksum.

    Raises ValueError if any required section is missing or empty.
    """
    if not required_sections:
        raise ValueError("required_sections must not be empty")

    missing_or_empty: list[str] = []
    data_point_count = 0

    for key in required_sections:
        if key not in sections:
            missing_or_empty.append(key)
            continue
        val = sections[key]
        if val is None:
            missing_or_empty.append(key)
        elif isinstance(val, str) and not val.strip():
            missing_or_empty.append(key)
        elif isinstance(val, (list, tuple, dict, set)) and len(val) == 0:
            missing_or_empty.append(key)

    for val in sections.values():
        if isinstance(val, (list, tuple, set)):
            data_point_count += len(val)
        elif isinstance(val, dict):
            data_point_count += len(val)
        elif isinstance(val, str) and val.strip():
            data_point_count += 1
        elif val is not None and not isinstance(val, (str, bool)):
            data_point_count += 1

    if missing_or_empty:
        return {
            "can_export": False,
            "missing_or_empty_sections": missing_or_empty,
            "data_point_count": data_point_count,
            "warnings": [],
            "checksum_line": None,
            "sha256": None,
        }

    warnings: list[str] = []
    if is_partial_snapshot:
        warnings.append("Report is built from a partial snapshot; verify missing periods before filing.")

    canonical = json.dumps(sections, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    digest = hashlib.sha256(canonical).hexdigest()

    return {
        "can_export": True,
        "missing_or_empty_sections": [],
        "data_point_count": data_point_count,
        "warnings": warnings,
        "sha256": digest,
        "checksum_line": f"SHA256:{digest} DATA_POINTS:{data_point_count}",
    }
