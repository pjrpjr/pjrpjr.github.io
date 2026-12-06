#!/usr/bin/env python3
"""Standalone verification tests for Sovereign Proof Hub (zero external deps)."""

from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

HUB_DIR = Path(__file__).resolve().parent
DOCS_INDEX = HUB_DIR / "docs" / "index.html"
ROOT_INDEX = HUB_DIR / "index.html"

EXPECTED_LINKS = [
    "https://pjrpjr.github.io/dd2vm/",
    "https://pjrpjr.github.io/part202-audit-lite/",
    "https://pjrpjr.github.io/gpu-carfax-lite/",
    "https://pjrpjr.github.io/nsa-safe-harbor/",
    "https://github.com/pjrpjr/dd2vm/issues/new?template=7-day-readiness-pack.yml",
    "https://github.com/pjrpjr/part202-audit-lite/issues/new?template=kovel-privileged-briefing.yml",
    "https://github.com/pjrpjr/gpu-carfax-lite/issues/new?template=pre-escrow-gpu-lot.yml",
    "https://github.com/pjrpjr/nsa-safe-harbor/issues/new?template=free-0-baa-835-audit.yml",
]


def _canonical_json(obj: object) -> bytes:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _extract_script(html_text: str) -> str:
    m = re.search(r"<script>\s*(.*?)\s*</script>", html_text, re.DOTALL)
    if not m:
        raise AssertionError("Inline <script> block missing")
    return m.group(1)


def _extract_embedded_certs(script_text: str) -> dict[str, str]:
    certs: dict[str, str] = {}
    for key in ("part202", "gpu", "dd2vm", "nsa"):
        m = re.search(rf"{key}:\s*(\"[^\n]*\")", script_text)
        if not m:
            raise AssertionError(f"Embedded cert '{key}' missing")
        certs[key] = json.loads(m.group(1))
    return certs


class SovereignHubTests(unittest.TestCase):
    def test_html_presence_sync_and_zero_cdn(self) -> None:
        self.assertTrue(DOCS_INDEX.is_file())
        self.assertTrue(ROOT_INDEX.is_file())
        docs_text = DOCS_INDEX.read_text(encoding="utf-8")
        root_text = ROOT_INDEX.read_text(encoding="utf-8")
        self.assertEqual(docs_text, root_text, "root index.html and docs/index.html must match")
        self.assertGreater(len(docs_text), 20000)
        self.assertNotRegex(docs_text, re.compile(r"<script[^>]+src=", re.I))
        self.assertNotRegex(docs_text, re.compile(r"<link[^>]+href=['\"]https?://", re.I))
        self.assertNotRegex(docs_text, re.compile(r"@import\s+url\(['\"]?https?://", re.I))

    def test_all_tool_and_crm_links_present(self) -> None:
        text = DOCS_INDEX.read_text(encoding="utf-8")
        for url in EXPECTED_LINKS:
            self.assertIn(url, text, f"Missing expected URL: {url}")

    def test_embedded_certs_verify_via_openssl(self) -> None:
        script_text = _extract_script(DOCS_INDEX.read_text(encoding="utf-8"))
        certs = _extract_embedded_certs(script_text)
        self.assertEqual(set(certs.keys()), {"part202", "gpu", "dd2vm", "nsa"})
        for name, raw_cert in certs.items():
            cert = json.loads(raw_cert)
            self.assertEqual(cert["schema"], "sovereign.attest.v1", name)
            payload_sha = hashlib.sha256(_canonical_json(cert["payload"])).hexdigest()
            self.assertEqual(payload_sha, cert["payload_sha256"], f"{name} payload_sha256 mismatch")
            env_body = {
                k: cert[k]
                for k in (
                    "schema",
                    "cert_id",
                    "adapter",
                    "subject",
                    "issued_at",
                    "nonce",
                    "key_fingerprint",
                    "payload_sha256",
                )
            }
            env_bytes = _canonical_json(env_body)
            self.assertEqual(hashlib.sha256(env_bytes).hexdigest(), cert["envelope_sha256"], name)
            sig_bytes = base64.b64decode(cert["signature_b64"], validate=True)
            with tempfile.TemporaryDirectory(prefix="hub_vrfy_") as td:
                p_pub = Path(td) / "pub.pem"
                p_msg = Path(td) / "msg.bin"
                p_sig = Path(td) / "sig.bin"
                p_pub.write_text(cert["pub_key_pem"], encoding="utf-8")
                p_msg.write_bytes(env_bytes)
                p_sig.write_bytes(sig_bytes)
                proc = subprocess.run(
                    [
                        "openssl",
                        "pkeyutl",
                        "-verify",
                        "-pubin",
                        "-inkey",
                        str(p_pub),
                        "-rawin",
                        "-in",
                        str(p_msg),
                        "-sigfile",
                        str(p_sig),
                    ],
                    capture_output=True,
                )
                self.assertEqual(proc.returncode, 0, f"OpenSSL verify failed for {name}: {proc.stderr!r}")

    def test_pure_js_verifier_in_node_when_available(self) -> None:
        node_bin = shutil.which("node") or (
            "/Users/a1-6/.local/node24/bin/node"
            if Path("/Users/a1-6/.local/node24/bin/node").is_file()
            else None
        )
        if not node_bin:
            self.skipTest("node not installed in CI/host")

        script_text = _extract_script(DOCS_INDEX.read_text(encoding="utf-8"))
        # Strip UI initialization tail and test verifyCertFull against all 4 embedded certs + tamper
        head = script_text.split("/* =========================================================================\n     * 3. UI Bindings")[0]
        probe_js = (
            head
            + """
(async () => {
  for (const [k, raw] of Object.entries(SAMPLE_CERTS)) {
    const res = await verifyCertFull(raw);
    if (!res.ok) throw new Error("JS verify failed for " + k + ": " + res.reason);
  }
  const obj = JSON.parse(SAMPLE_CERTS.gpu);
  obj.payload.grade = "FAIL";
  const bad = await verifyCertFull(JSON.stringify(obj));
  if (bad.ok) throw new Error("Tamper detection failed in JS!");
  console.log("NODE_JS_PURE_VERIFY_OK 4/4 + TAMPER=" + bad.reason);
})().catch((e) => { console.error(e); process.exit(1); });
"""
        )
        # Remove outer `(function () {` wrapper for standalone run
        probe_js = probe_js.replace('(function () {\n    "use strict";', '"use strict";', 1)
        with tempfile.TemporaryDirectory(prefix="hub_js_") as td:
            full_js_path = Path(td) / "full_script.js"
            full_js_path.write_text(script_text, encoding="utf-8")
            full_syn = subprocess.run([node_bin, "--check", str(full_js_path)], capture_output=True, text=True)
            self.assertEqual(full_syn.returncode, 0, f"Full script JS syntax check failed: {full_syn.stderr}")
            js_path = Path(td) / "verify_test.mjs"
            js_path.write_text(probe_js, encoding="utf-8")
            syn = subprocess.run([node_bin, "--check", str(js_path)], capture_output=True, text=True)
            self.assertEqual(syn.returncode, 0, f"JS syntax check failed: {syn.stderr}")
            run = subprocess.run([node_bin, str(js_path)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, f"JS verifier execution failed: {run.stderr}")
            self.assertIn("NODE_JS_PURE_VERIFY_OK 4/4", run.stdout)


if __name__ == "__main__":
    unittest.main()
