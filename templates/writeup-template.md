# <Lab or machine name>

| Platform | Difficulty | Date | Time spent | Tools | MITRE ATT&CK (v20) | CWE |
|---|---|---|---|---|---|---|
| PortSwigger / HTB (retired) / THM | Apprentice / Practitioner / Easy / ... | YYYY-MM-DD | ~X h | Burp, Nmap, ... | T1190, ... | CWE-89, ... |

> **Target:** <link to the lab, machine or room>.
> Done on an authorised practice platform. *HTB only:* retired on YYYY-MM-DD (checked on the machine page on YYYY-MM-DD).
> Flags, passwords, hashes and session tokens are redacted.

## Summary

Two sentences: what was vulnerable and what access it gave.

## Recon

What I looked at first and what I found: commands, trimmed output, screenshots with secrets redacted.

```text
$ nmap -sC -sV -oA nmap/initial <target>
(trim to the lines that matter)
```

## Vulnerability

The root cause in plain words. Why does it exist? What would the vulnerable code or config look like?

## Exploitation

Numbered steps. Explain **why** each step works, not only what was typed.

1. ...
2. ...

## Dead ends

What I tried that failed, and why it failed. (Interviewers ask about this more than about the happy path.)

## Detection and remediation (defender's view)

### Detect

- **Log source:** e.g. web server access log, WAF / ModSecurity audit log, application log, Sysmon, auditd.
- **What the attack looks like there:** one or two example log lines (redacted).
- **Detection logic:** the closest [SigmaHQ](https://github.com/SigmaHQ/sigma) rule if one exists (link it), or a Sigma-style idea of my own. Say what it would miss (false negatives) and what would trip it by accident (false positives).

### Fix

- **Code- or config-level fix:** the specific change (parameterised query, allow-list, header, permission), ideally as a short before/after snippet.
- **Reference:** the matching [OWASP Cheat Sheet](https://cheatsheetseries.owasp.org/) or vendor guidance.

## What I learned

Two or three lines.

## References

- The lab, machine or room page. PortSwigger labs: "Lab by PortSwigger Web Security Academy" plus the link (their terms require crediting them as author)
- CWE entry, ATT&CK technique page
- Any article or tool documentation I relied on (credit it)

<!--
Pre-publish checklist (delete nothing above this line by accident):
[ ] No flags, passwords, cracked hashes, session cookies or API keys (run: python scripts/check_secrets.py)
[ ] HTB: machine is RETIRED, not just expired. THM: room is marked RETIRED (AUP v2.0 section 8.2), otherwise no write-up at all. OTW: no level passwords.
[ ] Screenshots cropped; secrets masked with solid boxes (not blur); no Windows username or home-network IP visible
[ ] Burp Community cannot save projects: requests, responses and screenshots were saved as I went
[ ] Reasoning is my own; anything I learned from someone else's write-up is credited in References
[ ] README index updated with a link to this file
-->
