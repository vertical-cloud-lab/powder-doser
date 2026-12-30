#!/usr/bin/env python3
"""Redaction rules for SI Part 2, the same as those of the session-log ZIP's README.

The ZIP's README (powder-doser-ai-session-logs.zip, 10.5281/zenodo.25776443) says that
"credentials, e-mail addresses, IP addresses, phone numbers, share links, and private device
and network names were replaced with [REDACTED ...]". build_si_part2.py applies the same rules
to every GitHub post, title, file path and diff hunk, and again to the session replies (which
the ZIP had already redacted), before anything is rendered.

Three sources of values:
  1. Patterns (this file): e-mail addresses, IPv4/IPv6 and MAC addresses, phone numbers,
     share links and signed URLs, tailnet names, tokens and keys with known prefixes, literal
     passwords and secrets in assignments, credentials in connection strings and URLs.
  2. Values found by comparing the GitHub text with the ZIP's redacted copies of the same
     text (find_redacted_values): where a session read or wrote a comment, the ZIP's copy has
     "[REDACTED ...]" and the GitHub text has the value, so every value the ZIP's scripts and
     AI reviewers removed from a copy of GitHub text is removed here too, wherever it appears.
  3. Private values that only the build machine knows: the values of the environment variables
     named in PRIVATE_ENV (device host names, user names, passwords, tokens), and an optional
     private file of extra terms (--private-terms FILE: lines "category<TAB>value"), which is
     never committed.
No value is ever printed: reports give the type, the count and where (thread and post).
"""
import os
import re
from collections import Counter

MARK = "[REDACTED {}]"

# Environment variables whose values are private (host names, logins, secrets). Values shorter
# than 4 characters are skipped: they would match ordinary words.
PRIVATE_ENV = [
    "RPI_POWDER_DOSER_HOSTNAME", "RPI_POWDER_DOSER_USERNAME", "RPI_POWDER_DOSER_PASSWORD",
    "RPI_HOSTNAME", "RPI_USERNAME", "RPI_PASSWORD", "TAILSCALE_TAILNET", "TS_TAILNET",
    "GH_TOKEN", "GITHUB_TOKEN", "DEFAULT_WORKFLOW_TOKEN", "OVERRIDE_GITHUB_TOKEN",
    "GH_READ_PAT_STAGING", "ZENODO_API_TOKEN", "ZENODO_SANDBOX_API_TOKEN",
    "EDISON_PLATFORM_API_KEY", "ONSHAPE_ACCESS_KEY", "ONSHAPE_SECRET_KEY", "ONSHAPE_USERNAME",
    "ONSHAPE_PASSWORD", "BAMBU_USERNAME", "BAMBU_PASSWORD", "BAMBU_TOTP_SEED",
    "AWS_BEARER_TOKEN_BEDROCK", "AWS_SESSION_TOKEN", "AWS_SECRET_ACCESS_KEY", "AWS_ACCESS_KEY_ID",
    "YOUTUBE_UPLOAD_TOKEN_PICKLE_B64", "ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN",
    "MONGODB_URI", "MONGODB_PASSWORD", "HF_TOKEN", "OPENAI_API_KEY",
]

# Categories, as printed in the marker and counted in the report.
EMAIL, IP, IPV6, MAC, PHONE = "e-mail address", "IP address", "IP address", "MAC address", "phone number"
SHARE, SIGNED, TAILNET = "share link", "signed URL", "tailnet name"
TOKEN, ASSIGN, CONN = "token", "credential assignment", "connection string credentials"
KEY = "private key"
DEVICE = "private device or network name"

_URL_END = r"[^\s<>\"'`)\]]*"

# e-mail addresses, except SSH remotes such as git@github.com
_EMAIL = re.compile(r"(?<![\w.+-])[A-Za-z0-9][A-Za-z0-9._%+-]*@(?!github\.com\b)[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,24}\b")
_OCT = r"(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"
_IPV4 = re.compile(rf"(?<![\w.])(?:{_OCT}\.){{3}}{_OCT}(?![\w]|\.\d)")
_IPV4_KEEP = {"0.0.0.0", "127.0.0.1", "127.0.1.1", "255.255.255.255", "255.255.255.0"}
_H = r"[0-9A-Fa-f]{1,4}"
_IPV6 = re.compile(
    rf"(?<![\w:.])(?:(?:{_H}:){{7}}{_H}|(?:{_H}:){{1,7}}:(?:{_H}(?::{_H}){{0,6}})?|::(?:{_H}:){{0,6}}{_H})(?:/\d{{1,3}})?(?![\w:])")
_MAC = re.compile(r"(?<![\w:-])(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}(?![\w:-])")
_PHONE = re.compile(r"(?<![\w+./-])(?:\+?1[ .-]?)?\(?[2-9]\d{2}\)?[ .-]\d{3}[ .-]\d{4}(?![\w./-])"
                    r"|(?<![\w])\+(?:[2-9]\d{0,2})[ .-]?\d{2,4}[ .-]\d{3,4}[ .-]\d{3,4}(?![\w])")
_TAILNET = re.compile(r"\b[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.ts\.net\b|\btail[0-9a-f]{4,10}\b")
_SHARE = re.compile(
    r"https?://(?:"
    r"docs\.google\.com|drive\.google\.com|photos\.app\.goo\.gl|photos\.google\.com|forms\.gle|"
    r"(?:www\.)?dropbox\.com|dl\.dropboxusercontent\.com|1drv\.ms|onedrive\.live\.com|"
    r"[A-Za-z0-9-]+\.sharepoint\.com|(?:app\.)?box\.com/s|(?:www\.)?wetransfer\.com|we\.tl|"
    r"(?:www\.)?icloud\.com|[A-Za-z0-9-]*\.?zoom\.us/(?:rec|share|j)|teams\.microsoft\.com/l|"
    r"(?:www\.)?notion\.so|[A-Za-z0-9-]+\.notion\.site|send\.firefox\.com|mega\.nz|"
    r"discord\.gg|(?:www\.)?discord\.com/invite|chat\.whatsapp\.com|t\.me/(?:joinchat|\+)"
    r")" + _URL_END, re.I)
_SIGNED = re.compile(
    r"https?://[^\s<>\"'`)]*[?&](?:X-Amz-Signature|X-Amz-Credential|Signature|sig|jwt|se|sv|token|"
    r"access_token|email_token|auth|key|Expires|AWSAccessKeyId|response-content-disposition)=" + _URL_END, re.I)
_TOKENS = re.compile(
    r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-ant-[A-Za-z0-9_-]{20,}|"
    r"sk-(?:proj-)?[A-Za-z0-9_-]{32,}|AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|"
    r"xox[abprs]-[A-Za-z0-9-]{10,}|tskey-[A-Za-z0-9-]{10,}|glpat-[A-Za-z0-9_-]{20,}|"
    r"hf_[A-Za-z0-9]{30,}|eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}|"
    r"ya29\.[A-Za-z0-9_-]{20,}|AWS4-HMAC-SHA256[^\s\"']*Signature=[0-9a-f]{64})")
_PRIVKEY = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)", re.S)
# user:password@ in URLs and connection strings (mongodb+srv://u:p@host, https://u:p@host)
_CONN = re.compile(r"(?<=://)[^\s/:@<>\"'`]+:[^\s/@<>\"'`]+(?=@)")
# literal secrets in assignments; values that are references ($X, ${{ }}, <...>, ***) are kept
_ASSIGN = re.compile(
    r"(?i)\b((?:[A-Z0-9_]*_)?(?:password|passwd|passphrase|secret|api[_-]?key|access[_-]?key|"
    r"secret[_-]?key|auth[_-]?token|access[_-]?token|bearer|private[_-]?key|totp[_-]?seed))"
    r"(\"?\s*[:=]\s*[\"']?|\s+)"
    r"(?![$<*{%(]|os\.|env|process\.|secrets\.|getenv|true\b|false\b|none\b|null\b|required\b|"
    r"optional\b|stdin\b|redacted|xxx|\.\.\.|your|example|placeholder|the\b|is\b|was\b|and\b|or\b|"
    r"from\b|in\b|for\b|to\b|of\b|on\b|via\b|with\b|over\b|never\b|not\b|only\b|field\b|prompt\b|"
    r"dialog\b|login\b|value\b|values\b|string\b|file\b|step\b|input\b)"
    r"([A-Za-z0-9+/=_\-!@#%^&.]{8,})")
_BEARER = re.compile(r"(?i)\b(Authorization:\s*(?:Bearer|token|Basic)\s+)(?![$<*{])([A-Za-z0-9._~+/=-]{12,})")


def _looks_secret(v):
    """A literal assignment value that looks like a secret rather than a word or a path."""
    if len(v) < 8 or "/" in v[:1]:
        return False
    if re.fullmatch(r"[a-z]+(?:[-_][a-z]+)*", v):  # plain words: hunter-two style is rare here
        return False
    classes = sum(bool(re.search(p, v)) for p in (r"[a-z]", r"[A-Z]", r"\d", r"[^A-Za-z0-9]"))
    return classes >= 2


class Redactor:
    """Applies every rule to a text; counts redactions by (category, location)."""

    def __init__(self, extra_values=(), env=None):
        env = os.environ if env is None else env
        self.values = {}  # value -> category
        for name in PRIVATE_ENV:
            v = (env.get(name) or "").strip()
            if len(v) >= 4:
                self.values[v] = "credential" if re.search(r"TOKEN|KEY|PASSWORD|SECRET|SEED|PICKLE", name) \
                    else DEVICE
        for cat, v in extra_values:
            v = v.strip()
            if len(v) >= 3 and v not in self.values:
                self.values[v] = cat
        self._build_value_re()
        self.counts = Counter()      # (category, location) -> n
        self.by_category = Counter()

    def add_values(self, pairs):
        for cat, v in pairs:
            v = v.strip()
            if len(v) >= 3 and v not in self.values:
                self.values[v] = cat
        self._build_value_re()

    def _build_value_re(self):
        vals = sorted(self.values, key=len, reverse=True)
        if not vals:
            self._value_re = None
            return
        parts = []
        for v in vals:
            e = re.escape(v)
            # whole-word match for values that start/end with word characters
            # whole words, also inside URL-encoded text ("%20name%20")
            if re.match(r"\w", v):
                e = r"(?:(?<=%[0-9A-Fa-f]{2})|(?<![\w]))" + e
            if re.search(r"\w$", v):
                e = e + r"(?:(?=%[0-9A-Fa-f]{2})|(?![\w]))"
            parts.append(e)
        self._value_re = re.compile("|".join(parts))

    def _sub(self, rx, cat, text, loc, keep=None, group=None):
        def f(m):
            s = m.group(0)
            if keep and keep(m):
                return s
            self.counts[(cat, loc)] += 1
            self.by_category[cat] += 1
            if group is not None:
                return s[:m.start(group) - m.start(0)] + MARK.format(cat) + s[m.end(group) - m.start(0):]
            return MARK.format(cat)
        return rx.sub(f, text)

    def redact(self, text, loc):
        if not text:
            return text
        t = text
        if self._value_re is not None:
            def fv(m):
                cat = self.values[m.group(0)]
                self.counts[(cat, loc)] += 1
                self.by_category[cat] += 1
                return MARK.format(cat)
            t = self._value_re.sub(fv, t)
        t = self._sub(_PRIVKEY, KEY, t, loc)
        t = self._sub(_TOKENS, TOKEN, t, loc)
        t = self._sub(_CONN, CONN, t, loc)
        t = self._sub(_BEARER, TOKEN, t, loc, group=2)
        t = self._sub(_ASSIGN, ASSIGN, t, loc, keep=lambda m: not _looks_secret(m.group(3)), group=3)
        t = self._sub(_SIGNED, SIGNED, t, loc)
        t = self._sub(_SHARE, SHARE, t, loc)
        t = self._sub(_EMAIL, EMAIL, t, loc)
        t = self._sub(_TAILNET, TAILNET, t, loc)
        t = self._sub(_MAC, MAC, t, loc)
        t = self._sub(_IPV4, IP, t, loc, keep=lambda m: m.group(0) in _IPV4_KEEP
                      or all(int(o) < 10 for o in m.group(0).split(".")))  # 2.2.1.3: a section
        t = self._sub(_IPV6, IPV6, t, loc, keep=lambda m: not _ipv6_real(m.group(0)))
        t = self._sub(_PHONE, PHONE, t, loc)
        return t


def _ipv6_real(s):
    """Excludes times (12:30:45), ratios and C++ scopes that the IPv6 pattern can catch."""
    core = s.split("/")[0]
    if core in ("::", "::1"):
        return False
    groups = [g for g in core.split(":") if g]
    if "::" not in core and len(groups) < 8:
        return False
    if len(groups) < 3:
        return False
    if all(re.fullmatch(r"\d{1,2}", g) for g in groups):
        return False
    return any(len(g) >= 3 for g in groups) or bool(re.search(r"[a-fA-F]", core))


MARKER_RE = re.compile(r"\[REDACTED ([^\]]{1,80})\]")

# Categories of the ZIP's markers that name private values worth carrying over. The ZIP's
# "high-entropy string" rule also caught harmless run names and hashes, so it is left out;
# credentials among such strings are caught by the patterns above and by gitleaks.
CARRY = re.compile(
    r"IP address|e-mail|phone|share link|signed URL|tailnet|hostname|host name|Net ID|"
    r"network|Wi-Fi|device|connection string|credential|token|session cookie|MAC address|"
    r"private document|account identifier|account ID|gitleaks|staging-drop|link tracking|"
    r"login|user listing|Pi hostname|database", re.I)


def find_redacted_values(redacted_texts, corpus, min_left=12, min_right=6):
    """Values the ZIP redacted, recovered from the unredacted GitHub text.

    For every "[REDACTED x]" marker in a redacted text, take the text on each side of it (up
    to the neighbouring markers), find that context in the corpus (the GitHub text joined),
    and read off what stands between. Returns {(category, value): count}.
    """
    found = Counter()
    for rt in redacted_texts:
        ms = list(MARKER_RE.finditer(rt))
        for i, m in enumerate(ms):
            cat = m.group(1)
            if not CARRY.search(cat):
                continue
            lo = ms[i - 1].end() if i else 0
            hi = ms[i + 1].start() if i + 1 < len(ms) else len(rt)
            left = rt[max(lo, m.start() - 60):m.start()]
            right = rt[m.end():min(hi, m.end() + 40)]
            if len(left) < min_left or (len(right) < min_right and m.end() + len(right) < hi):
                continue
            # JSON-escaped copies in tool output: undo the common escapes
            for a, b in (("\\n", "\n"), ('\\"', '"'), ("\\\\", "\\")):
                left, right = left.replace(a, b), right.replace(a, b)
            pos = corpus.find(left)
            tries = 0
            while pos != -1 and tries < 5:
                start = pos + len(left)
                end = corpus.find(right, start, start + 300) if right else start
                if right and end != -1:
                    val = corpus[start:end]
                    if 3 <= len(val) <= 200 and "\n" not in val and "[REDACTED" not in val:
                        found[(cat, val)] += 1
                        break
                pos = corpus.find(left, pos + 1)
                tries += 1
    return found


def mask(v):
    """A value as it may appear in a log: its length and character classes only."""
    kinds = "".join(k for k, p in (("a", r"[a-z]"), ("A", r"[A-Z]"), ("9", r"\d"), ("#", r"[^A-Za-z0-9]"))
                    if re.search(p, v))
    return f"<{len(v)} chars {kinds}>"
