from __future__ import annotations
import csv
import io
import uuid
from clearcut.claims.model import Claim


def _to_seconds(s: str) -> float:
    s = s.strip()
    if not s:
        raise ValueError("Empty time value")
    if ":" not in s:
        return float(s)
    parts = [float(p) for p in s.split(":")]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    raise ValueError(f"Unrecognised time format: {s!r}")


def parse_csv(text: str, platform: str = "youtube") -> list[Claim]:
    """Parse claim CSV with columns: title,start,end,claimant,type[,notes].

    Missing optional columns are tolerated.
    """
    text = text.strip()
    if not text:
        return []
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ValueError("CSV is empty or has no header row.")
    required = {"start", "end"}
    missing = required - {f.lower() for f in reader.fieldnames}
    if missing:
        raise ValueError(
            f"CSV is missing required columns: {', '.join(sorted(missing))}. "
            "Expected header: title,start,end,claimant,type"
        )
    claims: list[Claim] = []
    for i, row in enumerate(reader, start=2):
        try:
            claims.append(
                Claim(
                    id=str(uuid.uuid4()),
                    title=(row.get("title") or "Untitled").strip(),
                    start=_to_seconds(row["start"]),
                    end=_to_seconds(row["end"]),
                    claimant=(row.get("claimant") or "").strip(),
                    claim_type=(row.get("type") or "audio").strip() or "audio",
                    source_platform=platform,
                    notes=(row.get("notes") or "").strip(),
                )
            )
        except (ValueError, KeyError) as e:
            raise ValueError(f"CSV row {i} invalid: {e}") from e
    return claims
