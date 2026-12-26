# SIO Skill Inventory
A read-only, offline inventory tool for downloaded AI-agent skills. It finds SKILL.md manifests, reports SHA-256 fingerprints, repeated names and possible warning patterns without importing or executing a skill. It requires Python 3.10+ and no third-party packages.

## Quick start (Windows / Linux / macOS)
    python skill_inventory.py "path-to-your-skills"
    python skill_inventory.py "path-to-your-skills" --fail-on-findings > report.json
    python -m unittest discover -s tests -v

Windows users may use `py -3` if `python` is unavailable. The root must be a directory. No files are modified by the scanner; the shell redirection in the example writes a local report. Exit codes: 0 = scan completed; 1 = input/read error; 2 = findings when requested. An empty report is not evidence that skills are safe.

### What the report tells you
- Relative paths and names, not manifest bodies; SHA-256 identifies byte-identical manifests, not identical whole directories.
- Repeated skill names and missing/invalid basic metadata.
- Heuristic warning labels for potentially dangerous instructions or commands. False positives and missed problems are expected.
- Skipped symbolic links and read errors; manifests larger than 1 MiB are not parsed. A limited scalar extraction is used, not a complete YAML parser.

### Safety and privacy
No uploads, network requests, AI calls, secret extraction, execution of downloaded scripts, installation, or automatic deletion. Reports may still contain private relative paths or names. Review before sharing. Scan stationary local folders, not paths concurrently modified by an untrusted process. The scanner is a first review aid, never a security audit or permission to run a skill. Inspect all scripts, permissions, source and dependencies separately.

## Development and maintenance
GitHub Actions is prepared to run tests on Linux and Windows on commits, pull requests and a weekly schedule, once uploaded to a repository with Actions enabled. Dependabot is configured for monthly maintenance of the GitHub Actions dependencies; updates require review. No automatic merges, publication or write permissions for the test job. See CONTRIBUTING.md and SECURITY.md. Initial version 0.1.0; locally tested on Python 3.12/Linux only.

## Deutsch
Das Werkzeug inventarisiert deine heruntergeladenen KI-Skills lokal, erkennt identische SKILL.md-Dateien und doppelte Namen und markiert auffällige Anweisungen. Es führt nichts aus. Es installiert oder löscht nichts. Ein leeres Warnprotokoll ersetzt keine Sicherheitsprüfung.

    python skill_inventory.py "C:\Pfad\zu\skills" > bericht.json

Für Fehler bitte nur künstliche Beispiele nutzen, keine privaten Dateien, API-Schlüssel oder Zugangsdaten veröffentlichen.
