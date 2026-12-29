from dataclasses import dataclass

from devtoolkit.models import RepositorySnapshot

LICENSES = {
    "MIT": (
        "A short permissive license that allows reuse, modification, and redistribution "
        "provided the copyright and license notice are retained."
    ),
    "Apache-2.0": (
        "A permissive license with an express patent license and conditions for redistribution."
    ),
    "GPL-3.0": (
        "A strong copyleft license; conveying covered derivative works generally requires "
        "providing corresponding source under GPL-3.0 terms."
    ),
    "BSD-3-Clause": (
        "A permissive license with notice requirements and a restriction on using contributor "
        "names to endorse derived products."
    ),
    "MPL-2.0": (
        "A file-level copyleft license: modifications to covered files remain under MPL terms, "
        "while larger works may combine files under other terms."
    ),
    "ISC": "A short permissive license with notice-retention conditions.",
    "Unlicense": (
        "A public-domain dedication/waiver with fallback terms; "
        "its effect can vary by jurisdiction."
    ),
}


@dataclass(frozen=True)
class LicenseResult:
    files: list[str]
    detected: list[str]
    characteristics: dict[str, str]
    warnings: list[str]
    note: str = "Informational identification only; this is not legal advice or a legal guarantee."

    def as_dict(self) -> dict:
        return {
            "files": self.files,
            "detected": self.detected,
            "characteristics": self.characteristics,
            "warnings": self.warnings,
            "note": self.note,
        }


def detect_license(snapshot: RepositorySnapshot) -> LicenseResult:
    candidates = sorted(
        path
        for path in snapshot.files
        if "/" not in path and path.lower().startswith(("license", "licence", "copying"))
    )
    detected: set[str] = set()
    for path in candidates:
        text = snapshot.contents.get(path, "").lower()
        filename = path.lower()
        if "apache" in filename or "apache license" in text and "version 2.0" in text:
            detected.add("Apache-2.0")
        elif "gpl-3" in filename or "gnu general public license" in text and "version 3" in text:
            detected.add("GPL-3.0")
        elif (
            "bsd-3" in filename
            or "redistribution and use in source and binary forms" in text
            and "neither the name" in text
        ):
            detected.add("BSD-3-Clause")
        elif "mpl-2" in filename or "mozilla public license" in text and "2.0" in text:
            detected.add("MPL-2.0")
        elif "unlicense" in filename or "this is free and unencumbered software" in text:
            detected.add("Unlicense")
        elif (
            "isc" in filename
            or "permission to use, copy, modify, and/or distribute this software" in text
        ):
            detected.add("ISC")
        elif "mit" in filename or "permission is hereby granted, free of charge" in text:
            detected.add("MIT")
    ordered = [name for name in LICENSES if name in detected]
    return LicenseResult(
        candidates,
        ordered,
        {name: LICENSES[name] for name in ordered},
        list(snapshot.warnings),
    )
