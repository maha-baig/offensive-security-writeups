---
title: "Penetration Test Report"
subtitle: "Internal lab engagement: Lab Corp (fictional client)"
author: "Maha Baig"
date: "YYYY-MM-DD"
lang: "en"
titlepage: true
titlepage-color: "1F2937"
titlepage-text-color: "FFFFFF"
titlepage-rule-color: "DC2626"
toc: true
toc-own-page: true
numbersections: true
colorlinks: true
---

<!--
How to use this template
1. Copy this file to reports/<YYYY-MM>-lab-pentest/report.md and put screenshots in evidence/ next to it.
2. Build the PDF: scripts/build-report.ps1 reports/<YYYY-MM>-lab-pentest  (needs pandoc + the Eisvogel template; see scripts/README.md)
3. Run python scripts/check_secrets.py before every commit.
Scoring: CVSS v3.1 Base is the primary severity (it is what NVD, Nessus and most public reports still show).
A CVSS v4.0 (CVSS-B) vector is added as a secondary line. Calculators: https://www.first.org/cvss/calculator/3.1 and https://www.first.org/cvss/calculator/4.0
-->

# Document control

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | YYYY-MM-DD | Maha Baig | First draft |
| 1.0 | YYYY-MM-DD | Maha Baig | Final, after retest |

**Classification:** Public. This is a lab exercise against systems the author owns; "Lab Corp" is fictional.

# Executive summary

*One page, no jargon. A manager should be able to read it in two minutes.*

- **Engagement goal:** ...
- **Overall risk rating:** Critical / High / Medium / Low, and one sentence on why.
- **Findings by severity:**

| Critical | High | Medium | Low | Informational |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |

- **Top three business risks:** ...
- **Top three strategic recommendations:** ...
- **Retest outcome:** X of Y findings fixed and verified.

# Scope and rules of engagement

| Item | Detail |
|---|---|
| Test type | Grey-box internal network and web application test |
| In scope | 192.168.56.10 (metasploitable2), 192.168.56.20:3000 (web-target: OWASP Juice Shop) |
| Out of scope | The host machine, any network other than the isolated host-only lab network |
| Test window | YYYY-MM-DD to YYYY-MM-DD |
| Allowed | Scanning, vulnerability validation, exploitation to prove impact |
| Not allowed | Denial of service, attacks outside the lab network |
| Authorisation | The tester owns every system in scope |
| Data handling | Only lab credentials were handled; secrets in evidence are masked |

**Lab environment:** VirtualBox 7.2.x on Windows 11, host-only network 192.168.56.0/24 with no route to the internet. Attacker: Kali Linux 20XX.X. Target sources and SHA-256 hashes are listed in Appendix C.

**Limitations:** lab targets, so no Environmental CVSS metrics; time-boxed to N hours; the targets are well-known training systems (findings were reproduced with my own evidence).

# Methodology

Testing followed the phases of **NIST SP 800-115** (planning, discovery, attack, reporting), organised along the **PTES** phases (PTES is no longer actively maintained but its structure is still widely used). Web testing followed the **OWASP Web Security Testing Guide v4.2**; each web finding lists its WSTG test ID.

| Phase | What was done | Tools (versions) |
|---|---|---|
| Discovery | Host and port discovery, service and version detection | Nmap 7.xx |
| Vulnerability scanning | Unauthenticated and credentialed network scans | Nessus Essentials 10.xx |
| Web testing | Manual testing through an intercepting proxy; one automated baseline scan | Burp Suite Community 20XX.x, ZAP 2.xx |
| Exploitation | Validation of findings to prove impact | Metasploit 6.x, manual exploits |
| Retest | Re-run of scans and exploits after fixes | as above |

**Severity:** CVSS v3.1 Base score (FIRST). A CVSS v4.0 Base vector is given for reference. The executive summary's business risk combines likelihood and impact in this environment.

# Findings summary

| ID | Title | Severity | CVSS v3.1 | Host | Status |
|---|---|---|---|---|---|
| F-01 | ... | Critical | 9.8 | 192.168.56.10 | Fixed on retest |
| F-02 | ... | High | 8.x | 192.168.56.20 | Open |

# Detailed findings

## F-01: <Title>

| Field | Value |
|---|---|
| Severity | Critical |
| CVSS v3.1 | 9.8 `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H` |
| CVSS v4.0 | `CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N` |
| Affected asset | 192.168.56.10, tcp/21 |
| References | CVE-XXXX-XXXX, CWE-XXX, WSTG-XXXX-XX |
| Status | Open / Fixed on retest (YYYY-MM-DD) |

**Description.** What is wrong, in two or three sentences.

**Evidence and reproduction.**

1. Step, with the command or request.
2. Step, with a captioned screenshot:

![F-01: caption saying what the screenshot proves](evidence/f01-example.png){ width=90% }

**Business impact.** What an attacker gains, in terms a client cares about.

**Remediation.** Specific and actionable: the version to upgrade to, the config line to change, the compensating control if a fix is not possible now.

**Retest.** What was changed, what was re-run, and the result.

*(Copy this block for each finding.)*

# Retest notes

| ID | Fix applied | Retest method | Result |
|---|---|---|---|
| F-01 | ... | Nmap + exploit re-run | Not exploitable |

# Appendix A: Port and service inventory

| Host | Port | Service | Version |
|---|---|---|---|
| | | | |

# Appendix B: Scanner summary

Summary of the Nessus results (plugin IDs, severity counts). Raw output is kept out of the report body.

# Appendix C: Lab sources and hashes

| Component | Source | SHA-256 |
|---|---|---|
| Metasploitable 2 | SourceForge / Rapid7 | ... |
| Kali Linux | kali.org | ... |
| OWASP Juice Shop | Docker image bkimminich/juice-shop:<tag> | ... |

# Appendix D: Severity definitions

| Severity | CVSS v3.1 range |
|---|---|
| Critical | 9.0–10.0 |
| High | 7.0–8.9 |
| Medium | 4.0–6.9 |
| Low | 0.1–3.9 |
| Informational | 0.0 / no direct impact |
