"""Sanitize attacker-sample text for a research repo.
Usage: python3 -I sanitize.py <in_file> <out_file>
Removes: IPv4/IPv6, domains/hostnames, emails, URLs, credential-looking assignments,
long secret-like tokens, private-key blocks, and honeypot canary/bait markers."""
import re, sys
src, dst = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf-8", errors="replace").read()
n = {}
def sub(name, pat, repl, flags=0):
    global text
    text, k = re.subn(pat, repl, text, flags=flags)
    if k: n[name] = n.get(name, 0) + k
# private key blocks
sub("privkey", r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", "<PRIVATE_KEY>", re.S)
# URLs first (keep scheme marker only)
sub("url", r"https?://[^\s'\"<>)]+", "<URL>")
# emails
sub("email", r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "<EMAIL>")
# IPv6 (rough) and IPv4 (incl. CIDR)
sub("ipv6", r"\b(?:[0-9a-fA-F]{1,4}:){2,7}[0-9a-fA-F]{0,4}\b", "<IPV6>")
sub("ipv4", r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:/\d{1,2})?\b", "<IP>")
# credential-looking assignments: keep the key name, drop the value
sub("cred", r"(?i)((?:pass(?:word|wd)?|passwd|pwd|token|secret|api[_-]?key|apikey|auth|cookie|sshpass|key|sid|bearer)[\w-]*)(\s*[=:]\s*|\s+)(['\"]?)[^\s'\"&;]{3,}\3", r"\1\2\3<REDACTED>\3")
sub("sshpass", r"(sshpass\s+-p\s+)\S+", r"\1<REDACTED>")
sub("bearer", r"(?i)(authorization:\s*bearer\s+)\S+", r"\1<REDACTED>")
# long hex / base64-ish tokens (keys, hashes, ids)
sub("hex", r"\b[0-9a-fA-F]{32,}\b", "<HEX>")
sub("b64", r"\b[A-Za-z0-9+/]{40,}={0,2}\b", "<B64>")
sub("cfut", r"\bcf[a-z]{0,3}ut_[A-Za-z0-9_\-]+", "<CF_TOKEN>")
sub("owner", r"(?i)kesiv|24goods|lanting|zayvex|ponyletter|zucchinistockton|tg-cc755|zpayz|xiaodou|vmcardio|zovocard|herosms|zzshu|bepusdt|cloudflare-account", "<OWNER_NAME>")
# hostnames / domains (any dotted name with a known TLD)
tlds = r"(?:com|net|org|cn|top|live|info|io|me|ru|xyz|site|app|dev|cloud|co|uk|de|tk|cc|pw|link|online|shop|vip|club|tech|biz|ai|us)"
sub("host", r"\b(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+" + tlds + r"\b", "<HOST>", re.I)
open(dst, "w", encoding="utf-8").write(text)
print(dst.rsplit("/", 1)[-1], sorted(n.items()))
