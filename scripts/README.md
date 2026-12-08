# Scripts

| Script | What it does |
|---|---|
| `check_secrets.py` | Fails if a file contains something that looks like a flag, a 32-hex hash, an OverTheWire password, a private key, a password hash, a JWT, a cloud or GitHub token, or an image with EXIF/XMP metadata. Warns about written-out passwords and Windows user paths. Matches are masked in the output. |
| `check_links.py` | Fails if a Markdown link or image points at a file that does not exist in the repo (so the README index never breaks). |
| `build-report.ps1` / `build-report.sh` | Runs the secret scan on a report, then builds `report.pdf` from `report.md` with pandoc and the Eisvogel template. |

The same checks run on GitHub Actions for every push (`.github/workflows/checks.yml`).

## One-time setup

1. **Pre-commit hook.** Blocks a commit that would publish a secret:

   ```sh
   git config core.hooksPath .githooks
   ```

2. **PDF toolchain** (only needed for the pentest report):
   - Install [pandoc](https://pandoc.org/installing.html) 3.x.
   - Install a LaTeX engine: [MiKTeX](https://miktex.org/download) on Windows (it fetches missing packages on first build), or `texlive-full` in WSL/Linux.
   - Download `eisvogel.latex` from the [Eisvogel releases](https://github.com/Wandmalfarbe/pandoc-latex-template/releases) and copy it to `%APPDATA%\pandoc\templates\` (Windows) or `~/.local/share/pandoc/templates/` (Linux).

## Daily use

```sh
python scripts/check_secrets.py          # whole repo
python scripts/check_links.py
python -m unittest discover -s tests     # tests for the two checkers
```

### False positives

If a line is safe to publish (for example a vendor's public default credential in the lab report), add `secret-scan: allow` to that line, usually inside an HTML comment, and say why:

```markdown
Default credentials msfadmin/msfadmin were accepted over SSH. <!-- secret-scan: allow (documented Metasploitable default) -->
```
