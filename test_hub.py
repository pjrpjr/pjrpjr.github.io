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
DOCS_CATALOG = HUB_DIR / "docs" / "catalog.html"
ROOT_CATALOG = HUB_DIR / "catalog.html"

_EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U0001F1E6-\U0001F1FF"
    "]"
)
_CJK_RE = re.compile(r"[\u4E00-\u9FFF\u3400-\u4DBF\u3000-\u303F\uFF00-\uFFEF]")
_FORBIDDEN_JARGON = (
    "foreman",
    "wish-machine",
    "wish machine",
    "wish90",
    "stall_singularity",
    "traffic throat",
    "s2 detonation",
    "e21 ",
    "e20 ",
    "atom 1",
    "atom 4",
    "8/8 atoms",
    "omega-cp",
)

ALL_TOOLS = (
    "dd2vm",
    "part202-audit-lite",
    "gpu-carfax-lite",
    "nsa-safe-harbor",
    "feedlock-45z-lite",
    "machlog-1230-lite",
    "bess-passport-lite",
    "humangate-admt-lite",
)

EXPECTED_LINKS = [
    "https://pjrpjr.github.io/dd2vm/",
    "https://pjrpjr.github.io/part202-audit-lite/",
    "https://pjrpjr.github.io/part202-audit-lite/report-2026.html",
    "https://pjrpjr.github.io/gpu-carfax-lite/",
    "https://pjrpjr.github.io/nsa-safe-harbor/",
    "https://pjrpjr.github.io/feedlock-45z-lite/",
    "https://pjrpjr.github.io/machlog-1230-lite/",
    "https://pjrpjr.github.io/bess-passport-lite/",
    "https://pjrpjr.github.io/humangate-admt-lite/",
    "https://github.com/pjrpjr/homebrew-sovereign",
    "https://github.com/pjrpjr/dd2vm/issues/new?template=7-day-readiness-pack.yml",
    "https://github.com/pjrpjr/part202-audit-lite/issues/new?template=kovel-privileged-briefing.yml",
    "https://github.com/pjrpjr/gpu-carfax-lite/issues/new?template=pre-escrow-gpu-lot.yml",
    "https://github.com/pjrpjr/nsa-safe-harbor/issues/new?template=free-0-baa-835-audit.yml",
    "https://github.com/pjrpjr/feedlock-45z-lite/issues/new/choose",
    "https://github.com/pjrpjr/machlog-1230-lite/issues/new/choose",
    "https://github.com/pjrpjr/bess-passport-lite/issues/new?template=b2b_enterprise_inquiry.yml",
    "https://github.com/pjrpjr/humangate-admt-lite/issues/new?template=b2b_kovel_audit_inquiry.yml",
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
    for key in ("part202", "gpu", "dd2vm", "nsa", "feedlock", "machlog", "bess", "humangate"):
        m = re.search(rf"{key}:\s*(\"[^\n]*\")", script_text)
        if not m:
            raise AssertionError(f"Embedded cert '{key}' missing")
        certs[key] = json.loads(m.group(1))
    return certs


def _openssl_verify_ed25519(pub_pem: str, msg_bytes: bytes, sig_b64: str) -> None:
    sig_bytes = base64.b64decode(sig_b64, validate=True)
    with tempfile.TemporaryDirectory(prefix="hub_vrfy_") as td:
        p_pub = Path(td) / "pub.pem"
        p_msg = Path(td) / "msg.bin"
        p_sig = Path(td) / "sig.bin"
        p_pub.write_text(pub_pem, encoding="utf-8")
        p_msg.write_bytes(msg_bytes)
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
        if proc.returncode != 0:
            raise AssertionError(f"OpenSSL Ed25519 verify failed: {proc.stderr!r}")


class SovereignHubTests(unittest.TestCase):
    def test_html_presence_sync_and_zero_cdn(self) -> None:
        self.assertTrue(DOCS_INDEX.is_file())
        self.assertTrue(ROOT_INDEX.is_file())
        self.assertTrue(DOCS_CATALOG.is_file())
        self.assertTrue(ROOT_CATALOG.is_file())
        docs_text = DOCS_INDEX.read_text(encoding="utf-8")
        root_text = ROOT_INDEX.read_text(encoding="utf-8")
        self.assertEqual(docs_text, root_text, "root index.html and docs/index.html must match")

        # TG-008 & SPEC-003 permanent homepage guards
        size_bytes = len(docs_text.encode("utf-8"))
        self.assertLess(size_bytes, 50_000, f"TG-008 violation: homepage {size_bytes} bytes (>= 50,000 B)")
        self.assertGreater(size_bytes, 4_000)
        for token in ("#FBFBF8", "#F3F3EF", "#10110F", "#118453"):
            self.assertIn(token, docs_text, f"Missing SPEC-003 token: {token}")
        for link in ("./catalog.html", "./iron-atoms/", "./llms.txt", "./.well-known/mcp.json", "https://github.com/pjrpjr/sovereign-verify-mcp"):
            self.assertIn(link, docs_text, f"Homepage missing expected link: {link}")
        self.assertIsNone(_EMOJI_RE.search(docs_text), "TG-008 violation: raw Emoji in homepage")
        self.assertIsNone(_CJK_RE.search(docs_text), "TG-008 violation: non-English CJK character in homepage")
        low = docs_text.lower()
        for banned in _FORBIDDEN_JARGON:
            self.assertNotIn(banned, low, f"TG-008 violation: internal jargon {banned!r} leaked")

        cat_docs = DOCS_CATALOG.read_text(encoding="utf-8")
        cat_root = ROOT_CATALOG.read_text(encoding="utf-8")
        self.assertEqual(cat_docs, cat_root, "root catalog.html and docs/catalog.html must match")
        self.assertGreater(len(cat_docs), 20000)

        for html_doc in (docs_text, cat_docs):
            self.assertNotRegex(html_doc, re.compile(r"<script[^>]+src=", re.I))
            self.assertNotRegex(html_doc, re.compile(r"<link[^>]+href=['\"]https?://", re.I))
            self.assertNotRegex(html_doc, re.compile(r"@import\s+url\(['\"]?https?://", re.I))

    def test_all_tool_install_and_crm_links_present(self) -> None:
        text = DOCS_CATALOG.read_text(encoding="utf-8")
        for url in EXPECTED_LINKS:
            self.assertIn(url, text, f"Missing expected URL: {url}")
        self.assertIn("brew tap pjrpjr/sovereign", text)
        for tool in ALL_TOOLS:
            self.assertIn(f"https://github.com/pjrpjr/{tool}", text)
            self.assertIn(f"brew install pjrpjr/sovereign/{tool}", text)
            self.assertIn(f"uvx --from git+https://github.com/pjrpjr/{tool} {tool} --help", text)

    def test_embedded_certs_verify_via_openssl(self) -> None:
        script_text = _extract_script(DOCS_CATALOG.read_text(encoding="utf-8"))
        certs = _extract_embedded_certs(script_text)
        self.assertEqual(len(certs), 8)
        for name, raw_cert in certs.items():
            cert = json.loads(raw_cert)
            payload_sha = hashlib.sha256(_canonical_json(cert["payload"])).hexdigest()
            self.assertEqual(payload_sha, cert["payload_sha256"], f"{name} payload_sha256 mismatch")

            if cert["schema"] == "sovereign.attest.v1":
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
                _openssl_verify_ed25519(cert["pub_key_pem"], env_bytes, cert["signature_b64"])
            elif cert["schema"] == "sovereign.cosign.v1":
                self.assertEqual(cert["status"], "BILATERAL_COSIGNED", name)
                tsa = cert["rfc3161_tsa"]
                tsq_bytes = base64.b64decode(tsa["tsq_der_b64"], validate=True)
                self.assertEqual(hashlib.sha256(tsq_bytes).hexdigest(), tsa["tsq_sha256"], name)
                self.assertIn(bytes.fromhex(payload_sha), tsq_bytes, name)

                primary = cert["primary"]
                cp = cert["counterparty"]
                self.assertNotEqual(primary["key_fingerprint"], cp["key_fingerprint"], name)
                p_env = _canonical_json({
                    "schema": cert["schema"],
                    "cert_id": cert["cert_id"],
                    "adapter": cert["adapter"],
                    "subject": cert["subject"],
                    "issued_at": cert["issued_at"],
                    "nonce": cert["nonce"],
                    "payload_sha256": cert["payload_sha256"],
                    "tsa_tsq_sha256": tsa["tsq_sha256"],
                    "primary_role": primary["role"],
                    "primary_key_fingerprint": primary["key_fingerprint"],
                    "expected_counterparty_role": cert["expected_counterparty_role"],
                })
                self.assertEqual(hashlib.sha256(p_env).hexdigest(), primary["envelope_sha256"], name)
                _openssl_verify_ed25519(primary["pub_key_pem"], p_env, primary["signature_b64"])

                cp_env = _canonical_json({
                    "schema": cert["schema"],
                    "cert_id": cert["cert_id"],
                    "adapter": cert["adapter"],
                    "subject": cert["subject"],
                    "nonce": cert["nonce"],
                    "payload_sha256": cert["payload_sha256"],
                    "tsa_tsq_sha256": tsa["tsq_sha256"],
                    "primary_envelope_sha256": primary["envelope_sha256"],
                    "primary_signature_sha256": hashlib.sha256(primary["signature_b64"].encode("ascii")).hexdigest(),
                    "counterparty_role": cp["role"],
                    "counterparty_key_fingerprint": cp["key_fingerprint"],
                    "countersigned_at": cp["signed_at"],
                })
                self.assertEqual(hashlib.sha256(cp_env).hexdigest(), cp["envelope_sha256"], name)
                _openssl_verify_ed25519(cp["pub_key_pem"], cp_env, cp["signature_b64"])
            else:
                self.fail(f"Unexpected cert schema {cert['schema']} for {name}")

    def test_pure_js_verifier_in_node_when_available(self) -> None:
        node_bin = shutil.which("node") or (
            "/Users/a1-6/.local/node24/bin/node"
            if Path("/Users/a1-6/.local/node24/bin/node").is_file()
            else None
        )
        if not node_bin:
            self.skipTest("node not installed in CI/host")

        script_text = _extract_script(DOCS_CATALOG.read_text(encoding="utf-8"))
        index_script = _extract_script(DOCS_INDEX.read_text(encoding="utf-8"))
        head = script_text.split("/* =========================================================================\n     * 3. UI Bindings")[0]
        probe_js = (
            head
            + """
(async () => {
  const keys = Object.keys(SAMPLE_CERTS);
  if (keys.length !== 8) throw new Error("Expected 8 certs, got " + keys.length);
  for (const [k, raw] of Object.entries(SAMPLE_CERTS)) {
    const res = await verifyCertFull(raw);
    if (!res.ok) throw new Error("JS verify failed for " + k + ": " + res.reason);
  }
  const obj1 = JSON.parse(SAMPLE_CERTS.gpu);
  obj1.payload.grade = "FAIL";
  const bad1 = await verifyCertFull(JSON.stringify(obj1));
  if (bad1.ok) throw new Error("Attest tamper detection failed in JS!");

  const obj2 = JSON.parse(SAMPLE_CERTS.bess);
  obj2.payload.escrow_verdict = "TAMPERED";
  const bad2 = await verifyCertFull(JSON.stringify(obj2));
  if (bad2.ok) throw new Error("Cosign payload tamper detection failed in JS!");

  const obj3 = JSON.parse(SAMPLE_CERTS.feedlock);
  obj3.counterparty.key_fingerprint = obj3.primary.key_fingerprint;
  const bad3 = await verifyCertFull(JSON.stringify(obj3));
  if (bad3.ok) throw new Error("Same-key self-cosign rejection failed in JS!");

  console.log("NODE_JS_PURE_VERIFY_OK 8/8 + TAMPER=" + bad1.reason + "|" + bad2.reason + "|" + bad3.reason);
})().catch((e) => { console.error(e); process.exit(1); });
"""
        )
        probe_js = probe_js.replace('(function () {\n    "use strict";', '"use strict";', 1)
        with tempfile.TemporaryDirectory(prefix="hub_js_") as td:
            full_js_path = Path(td) / "full_script.js"
            full_js_path.write_text(script_text, encoding="utf-8")
            full_syn = subprocess.run([node_bin, "--check", str(full_js_path)], capture_output=True, text=True)
            self.assertEqual(full_syn.returncode, 0, f"Full script JS syntax check failed: {full_syn.stderr}")
            idx_js_path = Path(td) / "index_script.js"
            idx_js_path.write_text(index_script, encoding="utf-8")
            idx_syn = subprocess.run([node_bin, "--check", str(idx_js_path)], capture_output=True, text=True)
            self.assertEqual(idx_syn.returncode, 0, f"Index script JS syntax check failed: {idx_syn.stderr}")
            js_path = Path(td) / "verify_test.mjs"
            js_path.write_text(probe_js, encoding="utf-8")
            syn = subprocess.run([node_bin, "--check", str(js_path)], capture_output=True, text=True)
            self.assertEqual(syn.returncode, 0, f"JS syntax check failed: {syn.stderr}")
            run = subprocess.run([node_bin, str(js_path)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, f"JS verifier execution failed: {run.stderr}")
            self.assertIn("NODE_JS_PURE_VERIFY_OK 8/8", run.stdout)


if __name__ == "__main__":
    unittest.main()
