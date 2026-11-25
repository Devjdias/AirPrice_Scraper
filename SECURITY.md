# Security Policy

The public package contains source code, installation instructions, license text,
example configuration, documentation, and selected public study materials under
`data/` and `validation/`. Local collection artifacts require a separate review
before publication.

Do not publish:

- `config/config.ini` with real local settings;
- service-account JSON files or any other credentials;
- private spreadsheet links or IDs and any associated access information;
- generated Excel files from `DADOS_BRUTOS/`;
- screenshots, saved HTML pages, or browser profiles from `LOGS/`;
- proxy lists, passwords, tokens, keys, or local `.env` files.

Use `config/config.example.ini` as the public configuration template. The browser
uses an isolated temporary profile and a local debugging connection. Profile
cleanup can fail after interrupted runs; close collection browsers when finished.

Screenshots and HTML can contain browsing information. HTML is normally deleted
even when Google Sheets is disabled or upload fails; the current version has no
setting to retain it for validation. MD5 checks used during cleanup are local
change checks, not authenticity guarantees.

The `.gitignore` rules help prevent accidental inclusion in version control;
they do not remove files already tracked or sanitize arbitrary ZIP archives.
Build the reviewed package from the project root with:

```powershell
powershell -NoProfile -File scripts\build_submission_zip.ps1
```

The resulting `scripts/airprice-software.zip` uses an explicit file list, including
the public dataset and validation supplements. It excludes local settings, logs,
raw outputs, credentials, caches, and existing archives. `PACKAGE_CONTENTS.txt`
lists included files and their SHA-256 hashes. Review new public supplements
before adding them to this list.

Generated archives are ignored by Git. Keep the GitHub source tree free of local
collection outputs and generated packages; create a ZIP separately when needed.

If a credential or token is exposed, revoke or rotate it with its provider.
For exposed private spreadsheet links or IDs, review sharing permissions and
restrict access as needed; an ID alone is not an authentication credential.
Remove exposed material from public files and history where applicable, and
generate a new package. Removing the latest copy does not invalidate copies
already downloaded.

To report a concern, use the project's issue tracker for a non-sensitive summary.
Do not attach credentials, private URLs, HTML dumps, or browsing data. Request a
private reporting channel if details contain sensitive information.
