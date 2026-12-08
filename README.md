# Offensive Security Write-ups

My hands-on notes from web, network and infrastructure security labs. Each write-up covers the attack **and** the defender's view: how to detect it and how to fix it.

> **Status: started December 2026.** Write-ups are added as labs are completed. The index below is the record of progress.

> **Authorised environments only.** Everything here was done on platforms built for practice (PortSwigger Web Security Academy, retired Hack The Box machines, TryHackMe) or on my own isolated lab VMs. Write-ups cover **retired** Hack The Box content only. Flags, passwords and other secrets are never published.

---

## Index

### Web (PortSwigger Web Security Academy)

| Topic | Lab | Level | Write-up |
|---|---|---|---|
| — | *First write-ups in progress* | — | — |

### Machines (retired Hack The Box machines and TryHackMe rooms)

| Machine / room | OS | Key techniques | Write-up |
|---|---|---|---|
| — | *Coming soon* | — | — |

### Penetration-test reports (own lab)

| Engagement | Scope | Report |
|---|---|---|
| — | *Planned: a full engagement against an isolated lab, written as a client report* | — |

### CTF

| Event | Challenge | Category | Write-up |
|---|---|---|---|
| — | *Planned* | — | — |

---

## How each write-up is structured

1. **Summary:** what was vulnerable and what access it gave
2. **Recon:** what I looked at first and what I found
3. **Vulnerability:** the root cause in plain words
4. **Exploitation:** numbered steps explaining *why* each one works
5. **Dead ends:** what I tried that failed, and why
6. **Detection and remediation:** log sources, detection ideas (Sigma-style), and the code- or config-level fix
7. **What I learned**

Techniques are tagged with [MITRE ATT&CK](https://attack.mitre.org) IDs where relevant.

## Areas covered (as write-ups are added)

- **Web:** SQL injection, XSS, CSRF, authentication, access control / IDOR, path traversal, command injection, SSRF, file upload, business logic, APIs, JWT, and attacks on LLM-powered web features
- **Network and infrastructure:** enumeration, service exploitation (with Metasploit and manually), and Linux and Windows privilege escalation
- **Reporting:** methodology based on the OWASP Web Security Testing Guide and PTES, with findings scored using CVSS v3.1

## Repository layout

```
web/portswigger/<topic>/<lab>.md
machines/htb/<machine>.md        # retired machines only
machines/thm/<room>.md
reports/<engagement>/            # report (Markdown + PDF) and redacted evidence
ctf/<event>/<challenge>.md
notes/                           # cheat sheets
templates/                       # write-up and report templates
```

## Roadmap

- [ ] Web: one write-up per topic, across 10+ topics
- [ ] Machines: 5 write-ups (Linux and Windows)
- [ ] One full penetration-test report on an isolated lab
- [ ] One CTF event, with challenge write-ups after it ends

## Disclaimer

These notes are for education and defence. Do not use any technique here against systems you do not own or have explicit written permission to test.

## Author

**Maha Baig**: MSc Applied Cybersecurity (Erasmus Mundus CyberMACS), Kadir Has University. [LinkedIn](https://www.linkedin.com/in/mahabaig26/)
