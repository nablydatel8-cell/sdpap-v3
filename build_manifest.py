#!/usr/bin/env python3
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


EPISODE_ID = "EP-2026-HEROY-BI-001"
EPISODE_TITLE = "Forensic Audit: Herbo / Herøy to BI Oslo Infrastructure Transition"
EVIDENCE_DIR = Path("./evidence")
OUTPUT_MANIFEST = Path("./manifest.json")
OUTPUT_README = Path("./README.md")


def calculate_sha256(file_path: Path) -> str:
    sha256_hash = hashlib.sha256()
    with file_path.open("rb") as artifact:
        for block in iter(lambda: artifact.read(65536), b""):
            sha256_hash.update(block)
    return sha256_hash.hexdigest()


def compute_merkle_root(hashes: list[str]) -> str:
    if not hashes:
        return hashlib.sha256(b"").hexdigest()

    current_level = sorted(hashes)
    while len(current_level) > 1:
        if len(current_level) % 2:
            current_level.append(current_level[-1])
        current_level = [
            hashlib.sha256((current_level[i] + current_level[i + 1]).encode("utf-8")).hexdigest()
            for i in range(0, len(current_level), 2)
        ]
    return current_level[0]


def build_manifest() -> dict:
    artifacts = []
    if EVIDENCE_DIR.is_dir():
        candidates = sorted(EVIDENCE_DIR.rglob("*"))
    else:
        candidates = sorted(
            path
            for path in Path(".").iterdir()
            if path.is_file() and path.suffix.lower() in {".eml", ".pdf", ".md", ".txt"}
        )

    for file_path in candidates:
        if not file_path.is_file() or file_path.name == "README.md":
            continue
        artifacts.append({
            "relative_path": file_path.as_posix(),
            "filename": file_path.name,
            "size_bytes": file_path.stat().st_size,
            "sha256": calculate_sha256(file_path),
        })

    return {
        "project": "SDPAP-V3",
        "episode_metadata": {
            "episode_id": EPISODE_ID,
            "title": EPISODE_TITLE,
            "timestamp_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "merkle_root": compute_merkle_root([item["sha256"] for item in artifacts]),
            "total_artifacts": len(artifacts),
        },
        "artifacts": artifacts,
        "status": "FINAL_IMMUTABLE_ANCHOR",
    }


def generate_readme(data: dict) -> str:
    meta = data["episode_metadata"]
    lines = [
        f"# SDPAP-v3 Audit Log: {meta['episode_id']}",
        "",
        f"## {meta['title']}",
        "",
        "**Системный статус:** Immutable Audit Record",
        f"**Время сборки (UTC):** `{meta['timestamp_utc']}`",
        f"**Merkle Root (Корневой хэш):** `{meta['merkle_root']}`",
        f"**Всего доказательных артефактов:** `{meta['total_artifacts']}`",
        "",
        "## Реестр криптографических отпечатков артефактов (SHA-256)",
        "",
        "| Относительный путь | Имя файла | Размер (Bytes) | SHA-256 Контрольная сумма |",
        "| :--- | :--- | ---: | :--- |",
    ]
    for item in data["artifacts"]:
        lines.append(
            f"| `{item['relative_path']}` | `{item['filename']}` | "
            f"{item['size_bytes']} | `{item['sha256']}` |"
        )
    lines.extend([
        "",
        "## Независимая проверка",
        "",
        "```bash",
        "python3 build_manifest.py",
        "python3 verify.py",
        "```",
    ])
    return "\n".join(lines) + "\n"


def main() -> int:
    try:
        data = build_manifest()
        OUTPUT_MANIFEST.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        OUTPUT_README.write_text(generate_readme(data), encoding="utf-8")
    except (OSError, ValueError) as error:
        print(f"Manifest build failed: {error}")
        return 1

    print(
        f"Manifest written: {len(data['artifacts'])} artifacts, "
        f"Merkle root {data['episode_metadata']['merkle_root']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
