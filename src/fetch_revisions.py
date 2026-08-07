"""
Fetch *earlier* WPP revisions for The Gambia, to be used as alternative
reconstructions of the same mortality history.

Why this exists
---------------
The Gambia has no death registration, so the WPP mortality series is a
reconstruction, not a record. Every WPP revision re-estimates the *same past*
using different data and methods. Fitting an identical forecasting model to
several revisions therefore isolates one component of uncertainty that standard
practice discards entirely: uncertainty about the input series itself.

Sources (all pinned to a commit, never a moving branch):
  wpp2022 - github.com/PPgp/wpp2022, data-raw/, single age x single year
            (byte-compatible layout with wpp2024)
  wpp2019 - github.com/PPgp/wpp2019, data/,     abridged age x 5-year period

Run:  python src/fetch_revisions.py
Out:  data/raw/wpp2022/*.tsv, data/raw/wpp2019/*.tsv, each with _manifest.json
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import requests

GAMBIA_CODE = "270"
ROOT = Path(__file__).resolve().parents[1]

# --- pinned revisions --------------------------------------------------------
# NOTE: mxB (both sexes) exists only from wpp2022 onward. For wpp2019 we take
# mxM/mxF and the analysis uses a single sex, which avoids inventing a both-sex
# aggregation the source never published.
REVISIONS: dict[str, dict] = {
    "wpp2022": {
        "repo": "PPgp/wpp2022",
        "sha": "9442c8f8cb3c32937f9a00039830ec50374e329f",
        "dir": "data-raw",
        "grid": "single-age x single-year",
        "estimates_end": 2021,
        "files": ["mxB.txt", "mxM.txt", "mxF.txt", "popM.txt", "popF.txt"],
    },
    "wpp2019": {
        "repo": "PPgp/wpp2019",
        "sha": "d0c446dbf61f5fa23d3e7fb89253ff7616ef71ca",
        "dir": "data",
        "grid": "abridged-age x 5-year period",
        "estimates_end": 2020,
        "files": ["mxM.txt", "mxF.txt"],
    },
}


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def fetch_one(session: requests.Session, rev: str, cfg: dict, fname: str) -> dict:
    """Stream one file and keep the header plus The Gambia's rows."""
    url = f"https://raw.githubusercontent.com/{cfg['repo']}/{cfg['sha']}/{cfg['dir']}/{fname}"
    header = None
    kept: list[str] = []
    with session.get(url, stream=True, timeout=300) as r:
        r.raise_for_status()
        for i, line in enumerate(r.iter_lines(decode_unicode=True)):
            if line is None:
                continue
            if i == 0:
                header = line
                continue
            if line.split("\t", 1)[0] == GAMBIA_CODE:
                kept.append(line)

    if header is None:
        raise RuntimeError(f"empty/invalid file: {rev}/{fname}")
    if not kept:
        raise RuntimeError(f"no rows for country {GAMBIA_CODE} in {rev}/{fname}")

    out_text = "\n".join([header] + kept) + "\n"
    out_path = ROOT / "data" / "raw" / rev / fname.replace(".txt", "_GMB.tsv")
    out_path.write_text(out_text, encoding="utf-8")

    return {
        "file": fname,
        "url": url,
        "saved_as": out_path.name,
        "n_data_rows": len(kept),
        "n_columns": len(header.split("\t")),
        "sha256": _sha256(out_text),
    }


def main() -> None:
    session = requests.Session()
    session.headers.update({"User-Agent": "gambia-pop-research/0.1"})

    for rev, cfg in REVISIONS.items():
        out_dir = ROOT / "data" / "raw" / rev
        out_dir.mkdir(parents=True, exist_ok=True)

        manifest = {
            "revision": rev,
            "source_repo": cfg["repo"],
            "pinned_sha": cfg["sha"],
            "source_dir": cfg["dir"],
            "grid": cfg["grid"],
            "estimates_end": cfg["estimates_end"],
            "country_code": GAMBIA_CODE,
            "downloaded_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "files": [],
        }

        print(f"\n{rev}  ({cfg['grid']}, estimates to {cfg['estimates_end']}) @ {cfg['sha'][:10]}")
        print(f"  {'file':<14}{'rows':>6}{'cols':>6}  status")
        print("  " + "-" * 40)
        for fname in cfg["files"]:
            try:
                rec = fetch_one(session, rev, cfg, fname)
                manifest["files"].append(rec)
                print(f"  {fname:<14}{rec['n_data_rows']:>6}{rec['n_columns']:>6}  ok")
            except Exception as e:  # noqa: BLE001 - report and continue
                manifest["files"].append({"file": fname, "error": repr(e)})
                print(f"  {fname:<14}{'':>6}{'':>6}  FAIL: {e!r}")

        (out_dir / "_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        ok = sum(1 for f in manifest["files"] if "error" not in f)
        print(f"  -> {ok}/{len(manifest['files'])} files in {out_dir}")


if __name__ == "__main__":
    main()
