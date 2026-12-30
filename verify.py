#!/usr/bin/env python3
import hashlib
import json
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

    verified = 0
    for item in artifacts:
        relative_path = item.get("relative_path")
        expected_hash = item.get("sha256")
        file_path = Path(relative_path)
        if not file_path.is_file():
            print(f"FAIL: missing artifact: {relative_path}")
            return False
        actual_hash = sha256(file_path)
        if actual_hash != expected_hash:
            print(f"FAIL: hash mismatch: {relative_path}")
            return False
        verified += 1

    print(f"PASS: {verified} artifacts verified")
    return True


if __name__ == "__main__":
    raise SystemExit(0 if verify_manifest() else 1)
