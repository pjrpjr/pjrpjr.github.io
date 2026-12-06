# Sovereign Proof Hub (`pjrpjr.github.io`)

[![Live Hub](https://img.shields.io/badge/Live%20Hub-pjrpjr.github.io-0ea5e9.svg)](https://pjrpjr.github.io/)
[![Homebrew Tap](https://img.shields.io/badge/Homebrew-pjrpjr%2Fsovereign-f59e0b.svg)](https://github.com/pjrpjr/homebrew-sovereign)
[![173-Domain Report](https://img.shields.io/badge/Part%20202%20Report-173%20US%20Domains-38bdf8.svg)](https://pjrpjr.github.io/part202-audit-lite/report-2026.html)
[![License: MIT](https://img.shields.io/badge/License-MIT-2ea44f.svg)](./LICENSE)
[![Zero CDN](https://img.shields.io/badge/Zero%20CDN-Pure%20JS%20Ed25519-10b981.svg)](./docs/index.html)

> **Unified Institutional Flagship Hub, 173-Domain Empirical Index & Zero-CDN Pure-JS Ed25519 / Bilateral RFC 3161 TSA Verifier**  
> Live URL: **[`https://pjrpjr.github.io/`](https://pjrpjr.github.io/)**  
> 173-Domain DOJ 28 CFR Part 202 Empirical Report: **[`report-2026.html`](https://pjrpjr.github.io/part202-audit-lite/report-2026.html)**

Unites all **8** standalone, zero-dependency MIT open-source verification tools, their Homebrew (`brew tap pjrpjr/sovereign`) and `uvx` install commands, and their structured enterprise B2B YAML intake forms:

| Tool | Live Interactive Web Tool | Repository & CLI | Enterprise Inquiry Form |
|---|---|---|---|
| **`dd2vm`** (`v0.1.0`) | [pjrpjr.github.io/dd2vm](https://pjrpjr.github.io/dd2vm/) | [pjrpjr/dd2vm](https://github.com/pjrpjr/dd2vm) | [7-Day Readiness Pack](https://github.com/pjrpjr/dd2vm/issues/new?template=7-day-readiness-pack.yml) |
| **`part202-audit-lite`** (`v0.2.0`) | [pjrpjr.github.io/part202-audit-lite](https://pjrpjr.github.io/part202-audit-lite/) · [173-Domain Report](https://pjrpjr.github.io/part202-audit-lite/report-2026.html) | [pjrpjr/part202-audit-lite](https://github.com/pjrpjr/part202-audit-lite) | [Privileged Kovel Briefing](https://github.com/pjrpjr/part202-audit-lite/issues/new?template=kovel-privileged-briefing.yml) |
| **`gpu-carfax-lite`** (`v0.1.0`) | [pjrpjr.github.io/gpu-carfax-lite](https://pjrpjr.github.io/gpu-carfax-lite/) | [pjrpjr/gpu-carfax-lite](https://github.com/pjrpjr/gpu-carfax-lite) | [Pre-Escrow GPU Lot](https://github.com/pjrpjr/gpu-carfax-lite/issues/new?template=pre-escrow-gpu-lot.yml) |
| **`nsa-safe-harbor`** (`v0.1.0`) | [pjrpjr.github.io/nsa-safe-harbor](https://pjrpjr.github.io/nsa-safe-harbor/) | [pjrpjr/nsa-safe-harbor](https://github.com/pjrpjr/nsa-safe-harbor) | [Free 0-BAA Safe Harbor 835 Audit](https://github.com/pjrpjr/nsa-safe-harbor/issues/new?template=free-0-baa-835-audit.yml) |
| **`feedlock-45z-lite`** (`v0.1.0`) | [pjrpjr.github.io/feedlock-45z-lite](https://pjrpjr.github.io/feedlock-45z-lite/) | [pjrpjr/feedlock-45z-lite](https://github.com/pjrpjr/feedlock-45z-lite) | [Form 7218 / TCI Pilot](https://github.com/pjrpjr/feedlock-45z-lite/issues/new/choose) |
| **`machlog-1230-lite`** (`v0.1.0`) | [pjrpjr.github.io/machlog-1230-lite](https://pjrpjr.github.io/machlog-1230-lite/) | [pjrpjr/machlog-1230-lite](https://github.com/pjrpjr/machlog-1230-lite) | [Jan-2027 Machinery + CRA Readiness](https://github.com/pjrpjr/machlog-1230-lite/issues/new/choose) |
| **`bess-passport-lite`** (`v0.1.0`) | [pjrpjr.github.io/bess-passport-lite](https://pjrpjr.github.io/bess-passport-lite/) | [pjrpjr/bess-passport-lite](https://github.com/pjrpjr/bess-passport-lite) | [Dual-Key SAT Escrow & IE Pilot](https://github.com/pjrpjr/bess-passport-lite/issues/new?template=b2b_enterprise_inquiry.yml) |
| **`humangate-admt-lite`** (`v0.1.0`) | [pjrpjr.github.io/humangate-admt-lite](https://pjrpjr.github.io/humangate-admt-lite/) | [pjrpjr/humangate-admt-lite](https://github.com/pjrpjr/humangate-admt-lite) | [Kovel-Privileged ADMT Inquiry](https://github.com/pjrpjr/humangate-admt-lite/issues/new?template=b2b_kovel_audit_inquiry.yml) |

## Quick Install (`Homebrew` & `uvx`)

```bash
brew tap pjrpjr/sovereign
brew install pjrpjr/sovereign/dd2vm pjrpjr/sovereign/part202-audit-lite \
  pjrpjr/sovereign/gpu-carfax-lite pjrpjr/sovereign/nsa-safe-harbor \
  pjrpjr/sovereign/feedlock-45z-lite pjrpjr/sovereign/machlog-1230-lite \
  pjrpjr/sovereign/bess-passport-lite pjrpjr/sovereign/humangate-admt-lite
```

## Included Pure-JS Cryptographic Verifier

`index.html` and `docs/index.html` embed a zero-CDN, zero-network pure-JavaScript verification engine (`SHA-256`, `SHA-512`, number-preserving Python-canonical JSON AST, RFC 8032 `Ed25519` + native WebCrypto cross-check, and RFC 3161 TSQ imprint validation) capable of verifying both `sovereign.attest.v1` and bilateral dual-key `sovereign.cosign.v1` certificates offline in-browser.

## Standalone Verification

```bash
python3 -W error::ResourceWarning -m unittest test_hub.py -v
```

## License

MIT License — see [LICENSE](./LICENSE).
