import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import build_manifest
import verify


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        self.evidence = self.root / "evidence"
        self.evidence.mkdir()
        (self.evidence / "b.eml").write_bytes(b"second")
        (self.evidence / "a.pdf").write_bytes(b"first")

    def tearDown(self):
        self.tempdir.cleanup()

    def test_manifest_hashes_sizes_and_merkle_root(self):
        old_evidence = build_manifest.EVIDENCE_DIR
        build_manifest.EVIDENCE_DIR = self.evidence
        try:
            data = build_manifest.build_manifest()
        finally:
            build_manifest.EVIDENCE_DIR = old_evidence

        self.assertEqual(data["episode_metadata"]["total_artifacts"], 2)
        for artifact in data["artifacts"]:
            path = self.root / artifact["relative_path"]
            self.assertEqual(path.stat().st_size, artifact["size_bytes"])
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), artifact["sha256"])

        hashes = sorted(item["sha256"] for item in data["artifacts"])
        combined = hashlib.sha256((hashes[0] + hashes[1]).encode("utf-8")).hexdigest()
        self.assertEqual(data["episode_metadata"]["merkle_root"], combined)

    def test_verifier_detects_hash_change(self):
        old_evidence = build_manifest.EVIDENCE_DIR
        build_manifest.EVIDENCE_DIR = self.evidence
        try:
            data = build_manifest.build_manifest()
        finally:
            build_manifest.EVIDENCE_DIR = old_evidence

        manifest_path = self.root / "manifest.json"
        manifest_path.write_text(json.dumps(data), encoding="utf-8")

        old_manifest = verify.MANIFEST
        verify.MANIFEST = manifest_path
        try:
            self.assertTrue(verify.verify_manifest())
            (self.evidence / "a.pdf").write_bytes(b"changed")
            self.assertFalse(verify.verify_manifest())
        finally:
            verify.MANIFEST = old_manifest

    def test_empty_merkle_root_is_sha256_of_empty_bytes(self):
        self.assertEqual(
            build_manifest.compute_merkle_root([]),
            hashlib.sha256(b"").hexdigest(),
        )

    def test_verifier_rejects_absolute_and_outside_paths(self):
        data = {
            "episode_metadata": {
                "total_artifacts": 1,
                "merkle_root": hashlib.sha256(b"").hexdigest(),
            },
            "artifacts": [{
                "relative_path": str(Path(self.tempdir.name) / "outside.pdf"),
                "size_bytes": 1,
                "sha256": hashlib.sha256(b"x").hexdigest(),
            }],
        }
        manifest_path = self.root / "manifest.json"
        manifest_path.write_text(json.dumps(data), encoding="utf-8")

        old_manifest = verify.MANIFEST
        verify.MANIFEST = manifest_path
        try:
            self.assertFalse(verify.verify_manifest())
        finally:
            verify.MANIFEST = old_manifest


if __name__ == "__main__":
    unittest.main()
