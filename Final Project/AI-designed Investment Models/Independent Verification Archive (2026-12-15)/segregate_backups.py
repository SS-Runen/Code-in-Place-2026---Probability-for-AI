"""Step 1: Segregate backups into PROTECTED_SCARCE_QUOTA_AND_UNIQUE_RAW and EXPENDABLE_REDUNDANT_DERIVED without deleting anything yet."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = next(p for p in Path(__file__).resolve().parents if (p / ".git").exists())
DATA_ROOT = REPO_ROOT / "Final Project" / "AI-designed Investment Models" / "Data Downloads" / "Pipeline data"
RAW_ROOT = DATA_ROOT / "raw"
BACKUPS_ROOT = DATA_ROOT / "processed" / "backups"

PROTECTED_DIR = BACKUPS_ROOT / "PROTECTED_SCARCE_QUOTA_AND_UNIQUE_RAW"
EXPENDABLE_DIR = BACKUPS_ROOT / "EXPENDABLE_REDUNDANT_DERIVED"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def copy_tree_with_manifest(src_dir: Path, dst_dir: Path, category: str, rationale: str, entries: list[dict]) -> None:
    if not src_dir.is_dir():
        raise FileNotFoundError(f"Missing expected source directory: {src_dir}")
    dst_dir.mkdir(parents=True, exist_ok=True)
    for src_path in sorted(p for p in src_dir.rglob("*") if p.is_file()):
        rel = src_path.relative_to(src_dir)
        dst_path = dst_dir / rel
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_path, dst_path)
        src_sha = sha256_file(src_path)
        dst_sha = sha256_file(dst_path)
        if src_sha != dst_sha:
            raise RuntimeError(f"SHA-256 mismatch copying {src_path} -> {dst_path}")
        entries.append({
            "category": category,
            "source_rel_to_data_root": str(src_path.relative_to(DATA_ROOT)),
            "protected_rel_to_protected_root": str(dst_path.relative_to(PROTECTED_DIR)),
            "bytes": dst_path.stat().st_size,
            "sha256": dst_sha,
            "rationale": rationale,
        })


def main() -> int:
    PROTECTED_DIR.mkdir(parents=True, exist_ok=True)
    EXPENDABLE_DIR.mkdir(parents=True, exist_ok=True)

    manifest_entries: list[dict] = []

    # 1. Rate-capped Alpha Vantage US open-train monthly-adjusted & splits JSONs
    copy_tree_with_manifest(
        RAW_ROOT / "stage3_prices" / "av_us",
        PROTECTED_DIR / "raw" / "stage3_prices" / "av_us",
        "scarce_quota_av_us_train",
        "Alpha Vantage free-tier (<=24/day) open-train US monthly-adjusted & splits JSONs; scarce quota.",
        manifest_entries,
    )

    # 2. Exact 2026-12-11 point-in-time listing snapshot that locked Gate 1
    copy_tree_with_manifest(
        RAW_ROOT / "stage1_frame",
        PROTECTED_DIR / "raw" / "stage1_frame",
        "point_in_time_gate1_listing_snapshot",
        "Exact 2026-12-11 point-in-time listing snapshot (AV/SEC/TWSE) used to construct & lock Gate 1 split; upstream listings drift daily.",
        manifest_entries,
    )

    # 3. Sealed Stage 4 locked-test AV directory (OS-level directory listing ONLY, zero file reads unless non-empty via stat/os.scandir)
    locked_av_src = RAW_ROOT / "stage4_locked_test_prices" / "av_us"
    if not locked_av_src.is_dir():
        raise FileNotFoundError(f"Missing expected directory: {locked_av_src}")
    locked_av_names = [e.name for e in os.scandir(locked_av_src)]
    if locked_av_names:
        raise RuntimeError(f"Expected 0 files in sealed locked-test AV dir before Day 2, found {len(locked_av_names)} entries; refusing to read.")
    locked_av_dst = PROTECTED_DIR / "raw" / "stage4_locked_test_prices" / "av_us"
    locked_av_dst.mkdir(parents=True, exist_ok=True)

    # 4. Pre-sync 5-economy OECD CSV preserved only in 2026-12-15_pre_sync_and_fix (overwritten in place by --sync-free-remote)
    oecd_pre_src = BACKUPS_ROOT / "2026-12-15_pre_sync_and_fix" / "raw" / "stage4_macro" / "oecd_stes_cli_multi.csv"
    if not oecd_pre_src.is_file():
        # Check if already moved
        alt = EXPENDABLE_DIR / "2026-12-15_pre_sync_and_fix" / "raw" / "stage4_macro" / "oecd_stes_cli_multi.csv"
        if alt.is_file():
            oecd_pre_src = alt
        else:
            raise FileNotFoundError(f"Missing pre-sync OECD CSV: {oecd_pre_src}")
    oecd_pre_dst = PROTECTED_DIR / "raw" / "stage4_macro" / "oecd_stes_cli_multi_pre_2026-12-15_sync.csv"
    oecd_pre_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(oecd_pre_src, oecd_pre_dst)
    oecd_sha = sha256_file(oecd_pre_dst)
    if oecd_sha != "defa3cc7160e42070ec9650b8578408bec94f0b778b1e0710fbd41a98c20572c":
        raise RuntimeError(f"Unexpected pre-sync OECD CSV SHA-256: {oecd_sha}")
    manifest_entries.append({
        "category": "unique_overwritten_raw_pre_sync",
        "source_rel_to_data_root": "processed/backups/2026-12-15_pre_sync_and_fix/raw/stage4_macro/oecd_stes_cli_multi.csv",
        "protected_rel_to_protected_root": str(oecd_pre_dst.relative_to(PROTECTED_DIR)),
        "bytes": oecd_pre_dst.stat().st_size,
        "sha256": oecd_sha,
        "rationale": "Only local copy of the pre-2026-12-15-sync 5-economy OECD SDMX CLI CSV overwritten in place during --sync-free-remote.",
    })

    # 5. Initial Stage 0/3 TWSE & AV probe snapshots
    copy_tree_with_manifest(
        RAW_ROOT / "twse_and_av_probes",
        PROTECTED_DIR / "raw" / "twse_and_av_probes",
        "stage0_3_initial_probes",
        "Initial Stage 0/3 TWSE and Alpha Vantage endpoint probe captures.",
        manifest_entries,
    )

    manifest = {
        "schema_version": "protected_scarce_quota_backup_manifest_v1",
        "created_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sealed_locked_test_av_file_count_verified_os_only": len(locked_av_names),
        "total_protected_files": len(manifest_entries),
        "total_protected_bytes": sum(item["bytes"] for item in manifest_entries),
        "entries": manifest_entries,
    }
    manifest_path = PROTECTED_DIR / "protected_backup_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    # 6. Move both derived backups under EXPENDABLE_REDUNDANT_DERIVED/ (no deletions yet!)
    moved = []
    for name in ("baseline_32226b4", "2026-12-15_pre_sync_and_fix"):
        src = BACKUPS_ROOT / name
        dst = EXPENDABLE_DIR / name
        if src.exists():
            if dst.exists():
                raise RuntimeError(f"Destination already exists: {dst}")
            shutil.move(str(src), str(dst))
            moved.append(name)
        elif dst.exists():
            moved.append(f"{name}(already_in_expendable)")
        else:
            raise FileNotFoundError(f"Expected backup missing: {src}")

    policy_text = f"""# Pipeline Backup Segregation Policy (`processed/backups/`)

**Updated (UTC):** `{manifest["created_at_utc"]}`

Backups under `Data Downloads/Pipeline data/processed/backups/` are strictly separated into two non-overlapping tiers so scarce-quota and non-reproducible point-in-time raw sources can never be confused with expendable derived/redundant copies:

## Tier 1 — PERMANENTLY PROTECTED (`PROTECTED_SCARCE_QUOTA_AND_UNIQUE_RAW/`)
**DO NOT DELETE.** Contains scarce-quota API pulls (Alpha Vantage `<= 24` calls/day), non-reproducible point-in-time Stage 1 listing snapshots (`2026-12-11`), overwritten pre-sync raw history, and initial AV/TWSE probe artifacts. Verified via `protected_backup_manifest.json` (`{manifest["total_protected_files"]}` files, `{manifest["total_protected_bytes"]}` bytes):
- `raw/stage3_prices/av_us/` (`72` Alpha Vantage open-train files)
- `raw/stage1_frame/` (`5` exact `2026-12-11` listing frame files that locked Gate 1)
- `raw/stage4_locked_test_prices/av_us/` (mirrored placeholder for post-Day-2 sealed AV files; OS-level check verified `0` files pre-Day-2)
- `raw/stage4_macro/oecd_stes_cli_multi_pre_2026-12-15_sync.csv` (`321,386` bytes, SHA-256 `defa3cc7160e42070ec9650b8578408bec94f0b778b1e0710fbd41a98c20572c` — only copy of pre-sync 5-economy OECD CSV)
- `raw/twse_and_av_probes/` (initial Stage 0/3 TWSE & AV probes)

## Tier 2 — EXPENDABLE / REDUNDANT (`EXPENDABLE_REDUNDANT_DERIVED/`)
Reproducible derived tables and duplicate copies of raw files still intact under `raw/`:
- `baseline_32226b4/` (`~195 MiB`, reproducible via `git archive 32226b4` + `raw/`)
- `2026-12-15_pre_sync_and_fix/` (`~297 MiB`, intermediate uncommitted derived tables + copies of `85/86` unchanged `raw/` files; the `1` overwritten OECD CSV is safely copied to Tier 1 above)

**Deletion rule:** Tier 2 (`EXPENDABLE_REDUNDANT_DERIVED/`) may be removed ONLY after all Layers 0–4 verification gates pass cleanly and Tier 1 SHA-256 integrity is re-verified.
"""
    (BACKUPS_ROOT / "BACKUP_POLICY.md").write_text(policy_text, encoding="utf-8")

    # Re-verify every entry in manifest on disk right now
    verified = 0
    for item in manifest_entries:
        p = PROTECTED_DIR / item["protected_rel_to_protected_root"]
        if not p.is_file():
            raise FileNotFoundError(f"Protected copy missing: {p}")
        if sha256_file(p) != item["sha256"]:
            raise RuntimeError(f"Protected copy hash mismatch: {p}")
        verified += 1

    print(json.dumps({
        "status": "ok",
        "moved_to_expendable": moved,
        "protected_files_verified": verified,
        "protected_bytes": manifest["total_protected_bytes"],
        "manifest_path": str(manifest_path),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
