"""Exercise release selection without downloading or installing anything."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


def release(tag, *, draft=False, preview=False):
    assets = []
    for arch, digest in (("arm64", "a"), ("x64", "b")):
        name = f"ClashLite-{tag[1:]}-windows-{arch}.zip"
        assets.append({
            "name": name, "state": "uploaded", "digest": "sha256:" + digest * 64,
            "browser_download_url": f"https://github.com/ClashLite/Clash-Lite/releases/download/{tag}/{name}",
        })
    return {"tag_name": tag, "draft": draft, "prerelease": preview, "assets": assets}


class StableRelease(unittest.TestCase):
    def check_selection(self, pages, expected):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "bucket/clashlite.json"
            output.parent.mkdir()
            output.write_bytes(b"previous")
            job = subprocess.run(
                [sys.executable, Path(__file__).with_name("update.py").resolve()],
                cwd=folder, input=json.dumps(pages).encode(), capture_output=True,
            )
            if expected is None:
                self.assertNotEqual(job.returncode, 0)
                self.assertEqual(output.read_bytes(), b"previous")
            else:
                self.assertEqual(job.returncode, 0, job.stderr)
                body = output.read_text(encoding="utf-8")
                self.assertIn(f'"{expected}"', body)
                for digest in ("a", "b"):
                    self.assertIn(digest * 64, body)

    def test_fix_between_releases_across_pages(self):
        original, fix = release("v0.6.3"), release("v0.6.3-fix")
        self.check_selection([[original], [fix]], "0.6.3-fix")
        self.check_selection([[fix], [original]], "0.6.3-fix")
        self.check_selection([[release("v0.6.4")], [fix]], "0.6.4")
        self.check_selection([[release("v0.10.0"), release("v0.9.9-fix")]], "0.10.0")

    def test_skip_unpublished_or_unsupported_tags(self):
        ignored = [release("v2.0.0-rc.1"), release("v2.0.0-beta.1"), release("v2.0.0-alpha.1"),
                   release("v2.0.0-fix.1"), release("v2.0.0", draft=True), release("v2.0.0-fix", preview=True)]
        self.check_selection([ignored, [release("v1.0.0")]], "1.0.0")
        self.check_selection([ignored], None)

    def test_invalid_release_keeps_existing_manifest(self):
        broken = release("v0.6.3-fix")
        broken["assets"][0]["digest"] = ""
        self.check_selection([[release("v0.6.3"), broken]], None)
        self.check_selection([[]], None)


if __name__ == "__main__":
    unittest.main()
