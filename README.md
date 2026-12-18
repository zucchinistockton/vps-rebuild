# vps-rebuild (PRIVATE)

Two things live here:

1. **`attacker-data/`**: sanitized attacker tooling and captured command transcripts, kept for defensive research. Every IP, hostname, domain, email, URL, credential-looking value, key, and honeypot bait/canary value has been replaced with a placeholder. See [`docs/attacker-data-index.md`](docs/attacker-data-index.md) for what was kept, what was dropped, and how.
2. **`docs/REBUILD-RUNBOOK.md`**: the operation manual for rebuilding every VPS that had leaked root access.

## Rules for this repo

- Private. Do not make it public.
- No IP addresses, hostnames, keys, passwords, or tokens are committed. Hosts are referred to by **alias** (`vps2`, `prodhost`, …). The alias-to-address map and all credentials live only on the workstation in `/root/.kesiv-local/` (mode 600), outside this repo.
- Anything new added to `attacker-data/` must go through `tools/sanitize.py` first, then be checked with the grep in the index doc.
- `.gitignore` blocks `raw/` and any credential-shaped file as a second line of defence.
