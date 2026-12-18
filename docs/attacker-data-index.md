# Attacker data: index, method, exclusions

Source: the owner's private attacker-tooling repository (created 2026-12-14, one commit), plus captured command transcripts collected from the honeypot fleet 2026-12-13 to 2026-12-17.

## What is kept

| Path | Contents | Count |
|---|---|---|
| `attacker-data/scripts/` | Attacker scripts: Python/shell/JS/SQL probes, scanners, DNS enumeration, Cloudflare DNS helpers, a card-key reader, an out-of-band listener, port/vhost sweeps | 60 files |
| `attacker-data/captured-commands/` | Sanitized command transcripts from the honeypot (`captured_attacker_commands.md`, `appendix.md`, `existing.md`) | 3 files |

Scripts keep their logic. Only the sensitive tokens listed below are replaced.

## What is dropped, and why

- **Target lists and scan output** (`scan/`, `runs/`, `w86999/*.txt`, `*.h`, `*.b`, `*.jsonl`, `*.gnmap`, `*.xml`, `*.log`, `*.out`): these are victim address lists. Removing every address would leave them empty, and they reproduce victim data rather than attacker technique.
- **Cloudflare credential file, zone id file, and DNS record exports** (`cf_tok`, `cf_zid`, `cf_dns.json`, `cf2.out`): credential-bearing. Dropped entirely, not sanitized. The token itself should be treated as potentially live and checked by the owner (see the runbook, §0.3).
- **Owner order exports** (`kesiv_orders.json`, `ko_*.json`): these are the owner's business data, not attacker data. Dropped.
- **Binary and database artifacts** (`tmp_i79272/db`, `tmp_i79272/b`, `w86999/t2prog`, `*.pyc`, `*.s` lists): not text, and they hold data rather than technique.
- **Honeypot bait and indexes** (`notify/iocs.json`, canaries, bait values, host fingerprints): these are the deception itself. Never published.
- **Secret-hit scanner output** (`secret_hits.txt`): dropped.

## Sanitization method (`tools/sanitize.py`)

Applied in this order to every kept file:

1. Private-key blocks → `<PRIVATE_KEY>`
2. URLs → `<URL>`
3. Email addresses → `<EMAIL>`
4. IPv6 and IPv4 (including CIDR) → `<IPV6>` / `<IP>`
5. Credential-looking assignments (`password=`, `token:`, `sshpass -p`, `Authorization: Bearer`, …) → key name kept, value → `<REDACTED>`
6. Long hex (≥32) and long base64-like strings (≥40) → `<HEX>` / `<B64>`
7. Cloudflare-style tokens (`cfut_…`) → `<CF_TOKEN>`
8. Owner, victim and vendor names (product, company, domain stems, supplier names) → `<OWNER_NAME>`
9. Any dotted hostname with a common TLD → `<HOST>`

Totals across the kept files: 188 `<IP>`, 100 `<HOST>`, 66 `<OWNER_NAME>`, 60 `<REDACTED>`, 56 `<URL>`, 6 `<B64>`, 1 `<HEX>`.

## Known limits

- Regex sanitization can miss an unusual format. Before any new file is committed, run the check below and read the matches yourself.
- Names that are plain words and not in the owner list (e.g., a made-up attacker handle) are kept. They identify the attacker's own tooling, not the owner.
- Sanitization removes the victim's identifiers, not the attacker's techniques. Some scripts reference attacker infrastructure by role (`<HOST>`), which is intentional.

## Verification command

```bash
cd /root/02project/vps-rebuild
grep -rEo '([0-9]{1,3}\.){3}[0-9]{1,3}|[A-Za-z0-9.-]+\.(com|cn|top|live|net|org|io|me|ru)\b|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+|BEGIN [A-Z ]*KEY|cfut_' . | sort | uniq -c
```

Expected output: empty.
