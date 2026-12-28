"""License normalization and commercial-use classification."""

from __future__ import annotations

from config import COMMERCIAL_RESTRICTED_MARKERS, COMMERCIAL_YES

ALIASES = {
    "apache 2.0": "Apache-2.0",
    "apache-2.0": "Apache-2.0",
    "apache license 2.0": "Apache-2.0",
    "mit": "MIT",
    "mit license": "MIT",
    "bsd-2-clause": "BSD-2-Clause",
    "bsd-3-clause": "BSD-3-Clause",
    "isc": "ISC",
    "mpl-2.0": "MPL-2.0",
    "unlicense": "Unlicense",
    "cc-by-4.0": "CC-BY-4.0",
    "cc0-1.0": "CC0-1.0",
    "cc0": "CC0-1.0",
    "gpl-3.0": "GPL-3.0",
    "agpl-3.0": "AGPL-3.0",
    "cc-by-nc-4.0": "CC-BY-NC-4.0",
}


def normalize_license(value: str | None) -> str | None:
    if not value:
        return None
    text = str(value).strip()
    if not text or text.upper() in {"NOASSERTION", "OTHER", "UNKNOWN", "NONE"}:
        return None
    mapped = ALIASES.get(text.lower())
    if mapped:
        return mapped
    for allowed in COMMERCIAL_YES:
        if text.lower() == allowed.lower():
            return allowed
    return text


def classify_commercial_use(*licenses: str | None) -> str:
    normalized = [normalize_license(item) for item in licenses if normalize_license(item)]
    if not normalized:
        return "unknown"
    for item in normalized:
        upper = item.upper()
        if any(marker.upper() in upper or marker.upper() in item for marker in COMMERCIAL_RESTRICTED_MARKERS):
            return "restricted"
        if item not in COMMERCIAL_YES:
            return "restricted"
    return "yes"


def license_summary(commercial_use: str, licenses: list[str | None]) -> str:
    names = [normalize_license(item) for item in licenses if normalize_license(item)]
    label = " / ".join(names) if names else "未声明协议"
    if commercial_use == "yes":
        return f"{label}（允许商用）"
    if commercial_use == "restricted":
        return f"{label}（受限或非商用）"
    return "协议未明，商用前请核查"
