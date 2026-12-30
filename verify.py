#!/usr/bin/env python3
import hashlib
import json
import argparse
import os
from pathlib import Path


MANIFEST = Path("./manifest.json")


def sha256(file_path: Path) -> str:
    digest = hashlib.sha256()
    with file_path.open("rb") as artifact:
        for block in iter(lambda: artifact.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_manifest() -> bool:
    if not MANIFEST.is_file():
        print(f"FAIL: manifest not found: {MANIFEST}")
        return False

    try:
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print(f"FAIL: invalid manifest: {error}")
        return False

    artifacts = data.get("artifacts")
    if not isinstance(artifacts, list):
        print("FAIL: manifest has no generated artifact list")
        return False

    expected_count = data.get("episode_metadata", {}).get("total_artifacts")
    if expected_count != len(artifacts):
        print("FAIL: artifact count mismatch")
        return False

    verified = 0
    archive_root = MANIFEST.resolve().parent
    for item in artifacts:
        relative_path = item.get("relative_path")
        expected_hash = item.get("sha256")
        expected_size = item.get("size_bytes")
        if not isinstance(relative_path, str):
            print("FAIL: invalid relative artifact path")
            return False
        path = Path(relative_path)
        if path.is_absolute():
            print(f"FAIL: absolute artifact path: {relative_path}")
            return False
        file_path = (archive_root / path).resolve()
        try:
            file_path.relative_to(archive_root)
        except ValueError:
            print(f"FAIL: artifact outside archive boundary: {relative_path}")
            return False
        if not file_path.is_file():
            print(f"FAIL: missing artifact: {relative_path}")
            return False
        actual_hash = sha256(file_path)
        if actual_hash != expected_hash:
            print(f"FAIL: hash mismatch: {relative_path}")
            return False
        if file_path.stat().st_size != expected_size:
            print(f"FAIL: size mismatch: {relative_path}")
            return False
        verified += 1

    current_level = sorted(
        item["sha256"] for item in artifacts if isinstance(item.get("sha256"), str)
    )
    while len(current_level) > 1:
        if len(current_level) % 2:
            current_level.append(current_level[-1])
        current_level = [
            hashlib.sha256(
                (current_level[index] + current_level[index + 1]).encode("utf-8")
            ).hexdigest()
            for index in range(0, len(current_level), 2)
        ]

    actual_root = current_level[0] if current_level else hashlib.sha256(b"").hexdigest()
    expected_root = data.get("episode_metadata", {}).get("merkle_root")
    if actual_root != expected_root:
        print("FAIL: Merkle root mismatch")
        return False

    print(f"PASS: {verified} artifacts verified")
    return True


def main() -> int:
    global MANIFEST

    parser = argparse.ArgumentParser(description="Verify an SDPAP evidence manifest")
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    args = parser.parse_args()

    MANIFEST = args.manifest
    return 0 if verify_manifest() else 1


if __name__ == "__main__":
    raise SystemExit(main())
