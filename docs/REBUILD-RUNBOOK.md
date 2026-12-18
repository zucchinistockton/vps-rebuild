# VPS rebuild runbook

Status as of 2026-12-18. Hosts are referred to by alias. The alias → address/port map and every credential live on the workstation in `/root/.kesiv-local/vps-inventory.json` (mode 600). Do not copy addresses or secrets into this repo.

Principle: **rebuild from the provider's clean image, never clean in place.** A host with root access by an attacker cannot be trusted after cleanup, because the attacker may have replaced binaries, the kernel, or boot files.

---

## 0. Before touching any host

### 0.1 Freeze and approve
- No production change without the owner's explicit approval for that specific change (the standing approval covers only the batches in `kesiv-standing-deploy-approval`).
- Declare a change window per host. Business services on `prodhost` and the DNS/proxy hosts must keep running until their replacement is verified.

### 0.2 Preserve evidence first
For each leaked host, before wiping:
1. Snapshot the disk through the provider console (or `dd` to an off-host store if no snapshot exists).
2. Copy `/var/log`, the journal (`journalctl --since ...`), `/root/.bash_history`, `/etc`, `/root/.ssh`, cron, systemd units, and any attacker files (quarantine folders such as `/root/quarantine-*` and `/var/forensics_*`) to the workstation under `/root/.kesiv-local/forensics/<alias>-<date>/`.
3. Record SHA-256 for every archive. Do not delete the forensic copies until the owner says so.

### 0.3 Credentials: rotate, verify, then rotate again
A credential that existed before 2026-12-17 is treated as burned, including the ones on the workstation's own LXD host. Rotate in this order and verify each one (old refused, new works):
1. Root and admin passwords for every host (new passwords only in `/root/.kesiv-local/*.pw`, mode 600).
2. SSH keys: generate new keys on the workstation; never reuse a key that was ever on a leaked host.
3. Cloudflare: the **Wrangler/dashboard login** must be revoked separately. Rolling API tokens does not revoke it. Owner action.
4. Cloudflare API token that was stored in an attacker-accessible repository (see attacker-data index): **the owner must check whether it is still valid and revoke it if so.** The agent tried to test it once and stopped; no conclusion has been reached.
5. GitHub: confirm the old classic PAT is dead (401), and check for deploy keys, webhooks, and Actions secrets on any repo the attacker could reach.
6. Telegram bot token, Turnstile, Google OAuth client secret, payment-gateway keys: rotate (see the incident memory for the open list).

---

## 1. Host inventory and decision

| Alias | Role | Status (2026-12-18) | Decision |
|---|---|---|---|
| `vps1` | Clash/proxy server, holds the honeytrap-defense repo | No confirmed leak in notes | Audit (§5). Rebuild if audit fails. |
| `vps2` | 1Panel + Docker services, owner's **frps** (confirmed owner's), honeypot ssh on 22, real sshd on the alternate port | **Root attacker-held to 2026-12-17 11:02**; `/etc/shadow` modified today | **Rebuild** (owner plans it). Preserve §0.2 evidence first. Details §6.1. |
| `devbox` | Former dev box; now the honeytrap host (ports 22/25822, 80/9999) | **Compromised** (x-ui importDB writes, proxy relay to prod). Owner keeps it as a honeypot | Keep as honeypot, **no commits, deploys, or secrets on it**. Rebuild the real side later. §6.2 |
| `devnew` | Current dev box (migrated 2026-12-17) | Clean per notes; 967 MB RAM limit | Keep. Review §5 quarterly. |
| `vps5` | Unknown role | Intrusion 2026-12-12/13; root password rotated 2026-12-18 | **Rebuild** after §0.2. §6.3 |
| `prodhost` | **Production LXD host** (container `c4-desktop` runs the app; `c1-proxy`, `c5-relay` sibling) | **Root-compromised 2026-12-11..14**. Business data lives here | **Do not wipe in one step.** Build a new host, migrate in batches (§4), cut over. §6.4 |
| `c5host` | Workstation's own LXD host | Compromised 2026-12-11..13; credentials before 12-17 burned | **Rebuild**. §6.5 |
| `vps8`, `vps9` | Owner VPS | Owner-confirmed addresses, no leak recorded | Audit (§5). |
| `vps10` | Unknown; has an `ops@maintenance` backdoor key and an `ssh.socket` unit | **Backdoored** (key present) | **Rebuild** from clean image. §6.6 |
| `tencent1` | Honeypot on 22; sshd on the alternate port | Reinstalled 2026-12-17; sweep 2026-12-18 clean | Keep. Audit (§5) on schedule. |

---

## 2. Baseline for every rebuilt host

Apply in this order. Each step is verified before the next.

### 2.1 Provision
- Reinstall from the provider's **stock image** via the console. Do not reuse a snapshot of a leaked disk.
- Record the image name and kernel in the host's build log (workstation only).

### 2.2 Access
```text
# /etc/ssh/sshd_config.d/10-hardening.conf
PermitRootLogin prohibit-password
PasswordAuthentication no
KbdInteractiveAuthentication no
PubkeyAuthentication yes
AllowUsers ops
MaxAuthTries 3
LoginGraceTime 20
```
- Create one non-root admin (`ops`) with sudo, key-only login. Root login by key only, and only from the workstation.
- Move sshd off 22 only when the host is not a honeypot. Use `ssh.service`, not `ssh.socket` (disable the socket unit).
- Remove any `authorized_keys` entry you did not create. Start from an empty file.
- Verify: `sshd -T | grep -E 'permitroot|passwordauth|allowusers'`.

### 2.3 Firewall
- `ufw default deny incoming`, `ufw default allow outgoing`.
- Allow only the ports this host's role needs (§3). Source-restrict admin ports to the workstation's egress address. Do not rely on source IP alone for any service that handles money or auth (owner rule).
- Verify: `ufw status verbose` and `ss -tulpn` must show only the listed ports.

### 2.4 Baseline services
- `unattended-upgrades` on, with security origin only.
- `fail2ban` for sshd and the web front end.
- `auditd` with rules for `/etc/passwd`, `/etc/shadow`, `/etc/sudoers*`, `/root/.ssh`, `/etc/cron*`, `/etc/systemd`, `/usr/bin`, `/usr/sbin`.
- `chrony` or `systemd-timesyncd`.
- Disable what the role does not need: `xrdp`, `avahi-daemon`, `cups`, `ollama`, `1panel` (unless owner wants it), Tencent/cloud agents (keep only if the provider requires them, and then pin their version).

### 2.5 Containers
- Docker with `userns-remap` or rootless where possible.
- Publish only on the loopback or an internal network, then front with Caddy/nginx on 80/443. **Never publish Redis, MySQL, Postgres, or graph DB ports on 0.0.0.0.** (The vps2 sweep found Redis 6379, MySQL 3306, and neo4j 7474/7687 bound publicly. Fix this on any host still running those.)
- Each container gets only its own env file. Secrets come from systemd credentials or SOPS+age, never from the image or the repo.

### 2.6 Backups
- Nightly encrypted backup off-host (not on the same provider account). Test a restore before calling the host done.

### 2.7 Verify before you put data on it
Run the sweep in §5 against the new host. It must come back with an empty "new since rebuild" list and no unexplained listeners.

---

## 3. Role templates

### 3.1 Proxy hosts (hysteria2 / VLESS / other web services)
- Dedicated host per protocol family. Do not share with the DB or the honeypot.
- Keep the proxy config in the repo as a template with placeholders. Real keys go in systemd credentials only.
- Rotate the reality/hysteria keys at build time. Any key that existed on a leaked host is retired.

### 3.2 DNS
- Authoritative zone: rebuild from an exported zone you have verified record by record against the provider's dashboard. Remove any record that points at a host you do not own (see §6.7).
- Recursion off for public interfaces.

### 3.3 Honeypot hosts (`devbox`, `tencent1`, `vps2` port 22)
- Isolated from the real network: no shared credentials, no reachable internal services, egress limited to the notifier.
- Never deploy the real build or real secrets on a honeypot.
- Keep the bait values out of the repo. They are the deception.

### 3.4 Production data host (`prodhost` replacement)
- LXD host + app container, with DB roles scoped per process (`app_api`, `app_delivery`, `app_procurement`, `app_owner`) and Redis ACL users per role (per AGENTS.md §1.10).
- Card-key vault private keys only in the delivery container, with no internet egress.
- Run an admin 2FA check before cutover (owner's 2FA; the agent cannot complete it).

---

## 4. Migrating business data gradually

Used for `prodhost` and any host holding live orders or payments. The owner wants this gradual.

1. **Inventory.** List each table and volume: row count, size, owner service, and whether it holds card secrets, payment records, or user PII.
2. **Stage.** Build the new host beside the old one. Restore the newest backup into staging. Run the migration test suite against it.
3. **Batch.** Move one service at a time (e.g., read-only catalog first, then orders, then payments last). Each batch needs its own owner approval.
4. **Verify each batch.** Row counts and checksums match. A sample of orders reconciles against the payment provider. No card-secret plaintext in logs.
5. **Cut over.** Short window, DNS TTL lowered in advance. Keep the old host read-only for 14 days.
6. **Rollback.** Revert DNS and re-enable the old writer. Do not delete the old data until the owner says so.
7. **Never** modify production directly without a validated plan (owner rule). Changes go through a PR, CI, and the deploy scripts.

---

## 5. Verification sweep (run on every host, before and after)

Read-only. Copy the script to the host with `bash -s`, and keep the output on the workstation.

The sweep checks:
- Identity: `hostname`, `uname -a`, OS version, uptime, boot command line.
- Listeners and established connections (`ss -tulpn`, `ss -tnp`), with unexplained listeners flagged.
- Processes: anything running from `/tmp`, `/dev/shm`, `/var/tmp`, or a deleted binary (`/proc/*/exe` containing "deleted").
- Accounts: UID 0 besides root, shells on service accounts, sudoers, new `sudoers.d` entries (note the cloud-init `NOPASSWD` default for `ubuntu` on cloud images; confirm it is expected).
- SSH: `authorized_keys` for root and every user (zero-length is expected on a fresh host), `sshd -T`, unit files for `ssh.socket` and `ssh.service`.
- Persistence: `/etc/cron*`, root crontab, `/etc/ld.so.preload`, `/etc/profile.d`, `/etc/rc.local`, all systemd units newer than the build date, and PAM modules.
- Files: `dpkg --verify` (or `rpm -Va`) for changed system binaries, SUID binaries changed since build, new files under `/usr`, `/etc`, `/root`, `/opt`, `/srv`, `/var/www`.
- Logs: successful SSH logins (`last -Fai`, journal `Accepted` lines) from sources other than the workstation.

Any hit on this list is not a sign of infection on its own. It is a reason to stop and check with the owner before proceeding.

### Known items from the 2026-12-18 sweeps (to verify, not conclusions)
- **vps2:** a Tencent `stargate` job runs as root every minute from `/etc/cron.d/sgagenttask`. Its install directory is writable by uid 501. Check the uid, then restrict the directory permissions or remove the agent (keep only if the provider needs it).
- **vps2:** `frps` is the owner's (confirmed). Its config path is `/etc/frp/frps.toml`. Keep it only if the owner still uses it.
- **vps2:** a honeypot `python3` owns port 22 (expected, the owner's). Its real sshd is on the alternate port.
- **vps2:** the `ubuntu` account has `NOPASSWD: ALL` sudo from cloud-init. Remove it on the rebuild, or keep it only with a key.

---

## 6. Per-host notes

### 6.1 vps2 (rebuild)
1. §0.2 preserve: the root user's files, `/etc/shadow` snapshot, `/root/quarantine-*`, and the honeypot state.
2. Rebuild from the stock image. Migrate only the owner's data, in the order of §4.
3. Services to rebuild on the new host: 1Panel (if still needed), the Docker stack (mysql, redis, neo4j, app containers), and the owner's frps (only if still in use).
4. **Do not** bring back Redis or MySQL on 0.0.0.0. Bind them to the internal network only.
5. Keep the honeypot on 22 only if the owner still wants it. It needs its own isolated host, not vps2.

### 6.2 devbox (honeypot)
- Keep the honeytrap services (cowrie on 22/25822, http on 80/9999). Leave them open per the owner.
- Do not commit, deploy, or store secrets here. The GitHub token and prod credentials on it are compromised.
- Relay for the payment gateway runs here and must move off. Owner action.

### 6.3 vps5 (rebuild)
- Rebuild after the §0.2 preserve step. Confirm the cause of the 12-12/13 intrusion from the evidence before restoring any service.

### 6.4 prodhost (replace, do not wipe)
1. Build the replacement host to §2 and §3.4.
2. Move the data in batches (§4). Keep the current container running until its batch is verified.
3. After the cutover, keep the old host read-only for 14 days, then wipe it once the owner says so.
4. Rotate every credential on the list in §0.3 before cutover.

### 6.5 c5host (rebuild)
- This is the workstation's own LXD host. Rebuild from stock. Move the workstation agent's helper files (`/root/.kesiv-local/`) off-host first, keeping them at 600.

### 6.6 vps10 (rebuild)
- The `ops@maintenance` key is a backdoor. Remove it, disable `ssh.socket` and password auth, and rebuild from the stock image. Do not trust any file on the host.

### 6.7 DNS and records
- The attacker's panel domain resolved to an address on a leaked host and to a honeypot. Any record that still points at a host you do not own must be removed. The list of names is kept on the workstation with the forensic evidence.

---

## 7. Open decisions for the owner

1. Confirm whether the Tencent `stargate` agent on vps2 is still needed.
2. Confirm the frps port list and whether frps should move to a rebuilt host.
3. Decide the cutover window for `prodhost`.
4. Confirm whether vps8 and vps9 should be rebuilt as a precaution.
5. Check whether the Cloudflare token stored in the attacker-scripts repo is still live, and revoke it if so.
6. Decide whether the honeypot stays on the dev box or moves to its own host.
