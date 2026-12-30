#!/usr/bin/env python3
"""Build paper/si_part2.pdf, "Supplementary Information, Part 2: design discussion and AI sessions".

What it holds:
  * every issue, pull request and discussion of the repository opened through CUTOFF (28 Dec
    2026), oldest first: the opening post, every comment, every review and every review comment
    (with the file and line it refers to), by people and by bots, in full;
  * under the comment that started it, each of the 496 Claude Code sessions of the session-log
    ZIP (10.5281/zenodo.25776443): model, start time, run link, number of tool calls and every
    reply of the agent. The tool calls, their output and the thinking text are left out (they
    are in the ZIP), and so are workflow and skill boilerplate.

Inputs (none of them is in the repository, because both hold unredacted text):
  --cache DIR   the JSON written by fetch_threads.py (threads, comments, reviews, users) and
                fetch_threads.py --runs (the Actions run of each session)
  --zip DIR     the unpacked powder-doser-ai-session-logs.zip (README.md, index.csv, sessions/)
  --private-terms FILE  optional, never committed: extra private values, "category<TAB>value"

Privacy: redact.py applies the ZIP's redaction rules to every text before rendering (patterns,
private values from the environment, and values found by comparing the GitHub text with the
ZIP's redacted copies of it); omissions.json leaves out the passages that looked up a private
individual's details. The report (si_part2_report.json, next to the PDF) gives counts by type
and location only, never a value.

Rendering: Markdown is converted with cmark-gfm (GitHub's own parser) for GitHub posts, and with
markdown-it-py for the agent's replies (terminal text, so raw HTML stays visible as text); math
is set with KaTeX (node), emoji with the monochrome Noto Emoji font (so no Type 3 fonts), and
the HTML is printed by headless Chrome (Playwright). The table of contents gets its page
numbers from a first print (Chrome's named destinations), and the PDF's bookmarks are written
with pikepdf.

    python3 paper/si_part2/fetch_threads.py --cache /tmp/si_part2_cache
    python3 paper/si_part2/fetch_threads.py --cache /tmp/si_part2_cache --runs ZIPDIR/index.csv
    python3 paper/si_part2/build_si_part2.py --cache /tmp/si_part2_cache --zip ZIPDIR

Needs: Python packages cmarkgfm, markdown-it-py, mdit-py-plugins, linkify-it-py, emoji,
beautifulsoup4, lxml, playwright, pikepdf, pymupdf; Google Chrome; node with the katex package
(KATEX_DIR or NODE_PATH); fonts Noto Sans, Noto Sans Mono, Noto Sans Symbols/Symbols2, Noto Sans
Math, Noto Emoji (monochrome; do not install Noto Color Emoji, whose bitmaps print as Type 3).
"""
import argparse
import csv
import datetime as dt
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent
REPO_ROOT = PAPER.parent
sys.path.insert(0, str(HERE))
import redact  # noqa: E402

REPO = "vertical-cloud-lab/powder-doser"
GH = f"https://github.com/{REPO}"
CUTOFF = "2026-12-29T00:00:00Z"   # through 28 December 2026 (UTC); nothing was posted 29 Dec 00:00-07:00 UTC
ZENODO_LOGS = "https://doi.org/10.5281/zenodo.25776443"
PAPER_TITLE = ("An open-source powder doser for autonomous alloy discovery, designed by engineers "
               "and modelled by AI agents")
AUTHORS = "Sam Charles, Will Mulberry, Luke Winters and Sterling G. Baird"
DOC_TITLE = "Supplementary Information, Part 2: design discussion and AI sessions"
# the four authors' GitHub accounts (Sterling has three)
AUTHOR_LOGINS = {"swcharles": "Sam Charles", "williamulbz": "Will Mulberry", "lbwinters": "Luke Winters",
                 "sgbaird": "Sterling G. Baird", "sgbaird-alt": "Sterling G. Baird",
                 "sgbaird-yolo": "Sterling G. Baird"}
CONTRIB_NOTE = "Left out: discussion of a person's contributions"
LICENSE_NOTE = ("Posts by people other than the authors are reproduced from the public repository. "
                "They remain their authors' own and are not covered by this article's license.")
AGENT_LOGINS = {"claude[bot]": "Claude Code", "Copilot": "GitHub Copilot coding agent",
                "copilot-swe-agent[bot]": "GitHub Copilot coding agent",
                "copilot-pull-request-reviewer[bot]": "GitHub Copilot code review",
                "github-actions[bot]": "GitHub Actions workflow"}
SPINNER = "5ac382c7-e004-429b-8e35-7feb3e8f9c6f"
MODEL_NAMES = {"claude-opus-5-5": "Claude Opus 5.5", "claude-opus-5": "Claude Opus 5",
               "claude-fable-5": "Claude Fable 5", "claude-fable-5-1": "Claude Fable 5.1",
               "claude-opus-4-8": "Claude Opus 4.8", "claude-sonnet-5": "Claude Sonnet 5",
               "claude-fable-5-2": "Claude Fable 5.2", "claude-sonnet-5-5": "Claude Sonnet 5.5"}


def die(msg):
    sys.exit(f"build_si_part2: {msg}")


def ts(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")


def fmt_time(s, seconds=False):
    return ts(s).strftime("%Y-%m-%d %H:%M:%S UTC" if seconds else "%Y-%m-%d %H:%M UTC")


def esc(s):
    return html.escape(s or "", quote=True)


def model_name(m):
    if not m:
        return "unknown model"
    if m in MODEL_NAMES:
        return MODEL_NAMES[m]
    return m


# --------------------------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------------------------

def load_cache(cache):
    def j(name):
        p = cache / f"{name}.json"
        if not p.exists():
            die(f"{p} missing: run fetch_threads.py first")
        return json.loads(p.read_text(encoding="utf-8"))
    return {k: j(k) for k in ("issues", "pulls", "issue_comments", "review_comments", "reviews",
                              "discussions", "users", "runs", "meta")}


def load_sessions(zipdir):
    rows = list(csv.DictReader(open(zipdir / "index.csv", encoding="utf-8", newline="")))
    sessions = []
    for row in rows:
        path = zipdir / "sessions" / row["file"]
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            die(f"checksum mismatch for {row['file']}")
        events = [json.loads(l) for l in data.decode("utf-8").split("\n") if l]  # split on \n only
        sessions.append({"file": row["file"], "run_url": row["run_url"],
                         "run_id": row["run_url"].rstrip("/").split("/")[-1],
                         "starting_model": row["starting_model"], "models_used": row["models_used"],
                         "n_prompts": int(row["prompts"]), "n_replies": int(row["replies"]),
                         "n_tool_calls": int(row["tool_calls"]), "events": events})
    return sessions


# --------------------------------------------------------------------------------------------
# Threads and posts
# --------------------------------------------------------------------------------------------

def num_of(url):
    return int(url.rstrip("/").split("/")[-1])


def build_threads(d):
    pulls = {p["number"]: p for p in d["pulls"]}
    threads = {}
    for i in d["issues"]:
        n = i["number"]
        is_pr = "pull_request" in i
        p = pulls.get(n, {})
        threads[n] = {
            "number": n, "kind": "Pull request" if is_pr else "Issue", "title": i["title"],
            "url": i["html_url"], "created": i["created_at"], "closed": i.get("closed_at"),
            "merged": p.get("merged_at"), "state": i["state"], "author": i["user"]["login"],
            "labels": [l["name"] for l in i.get("labels", [])],
            "head": (p.get("head") or {}).get("ref"), "base": (p.get("base") or {}).get("ref"),
            "posts": [{"id": f"i{n}", "kind": "opening post", "author": i["user"]["login"],
                       "created": i["created_at"], "updated": i["updated_at"], "url": i["html_url"],
                       "body": i.get("body") or ""}],
        }
    for disc in d["discussions"]:
        n = disc["number"]
        t = threads[n] = {
            "number": n, "kind": "Discussion", "title": disc["title"], "url": disc["url"],
            "created": disc["createdAt"], "closed": disc.get("closedAt"), "merged": None,
            "state": "closed" if disc.get("closed") else "open",
            "author": (disc.get("author") or {}).get("login") or "ghost",
            "labels": [], "category": (disc.get("category") or {}).get("name"),
            "head": None, "base": None,
            "posts": [{"id": f"d{n}", "kind": "opening post", "author": (disc.get("author") or {}).get("login") or "ghost",
                       "created": disc["createdAt"], "updated": disc.get("updatedAt") or disc["createdAt"],
                       "url": disc["url"], "body": disc.get("body") or ""}],
        }
        for c in disc["comments"]:
            t["posts"].append({"id": f"dc{c['databaseId']}", "kind": "discussion comment",
                               "author": (c.get("author") or {}).get("login") or "ghost",
                               "created": c["createdAt"], "updated": c["createdAt"], "url": c["url"],
                               "body": c.get("body") or "", "minimized": c.get("isMinimized")})
            for r in c["replies"]["nodes"]:
                t["posts"].append({"id": f"dr{r['databaseId']}", "kind": "discussion reply",
                                   "author": (r.get("author") or {}).get("login") or "ghost",
                                   "created": r["createdAt"], "updated": r["createdAt"], "url": r["url"],
                                   "body": r.get("body") or "", "minimized": r.get("isMinimized"),
                                   "reply_to": (c.get("author") or {}).get("login")})
    for c in d["issue_comments"]:
        n = num_of(c["issue_url"])
        threads[n]["posts"].append({"id": f"c{c['id']}", "cid": c["id"], "kind": "comment",
                                    "author": c["user"]["login"], "created": c["created_at"],
                                    "updated": c["updated_at"], "url": c["html_url"],
                                    "body": c.get("body") or ""})
    rc_by_id = {c["id"]: c for c in d["review_comments"]}
    for c in d["review_comments"]:
        n = num_of(c["pull_request_url"])
        parent = rc_by_id.get(c.get("in_reply_to_id"))
        threads[n]["posts"].append({
            "id": f"r{c['id']}", "kind": "review comment", "author": c["user"]["login"],
            "created": c["created_at"], "updated": c["updated_at"], "url": c["html_url"],
            "body": c.get("body") or "", "path": c.get("path"),
            "line": c.get("line") or c.get("original_line"), "start_line": c.get("start_line") or c.get("original_start_line"),
            "outdated": c.get("line") is None and c.get("subject_type") != "file",
            "subject_type": c.get("subject_type"), "side": c.get("side"), "diff_hunk": c.get("diff_hunk") or "",
            "commit": (c.get("original_commit_id") or c.get("commit_id") or "")[:7],
            "reply_to": parent["user"]["login"] if parent else None})
    for n, revs in d["reviews"].items():
        for r in revs:
            if not r.get("submitted_at"):
                continue
            body = r.get("body") or ""
            state = r.get("state")
            if not body.strip() and state == "COMMENTED":
                continue  # an empty review that only groups its review comments
            threads[int(n)]["posts"].append({
                "id": f"v{r['id']}", "kind": "review", "author": (r.get("user") or {}).get("login") or "ghost",
                "created": r["submitted_at"], "updated": r["submitted_at"], "url": r.get("html_url"),
                "body": body, "state": state})
    for t in threads.values():
        order = {"opening post": 0}
        t["posts"].sort(key=lambda p: (order.get(p["kind"], 1), p["created"], p["id"]))
    return threads


# --------------------------------------------------------------------------------------------
# Sessions: which comment started each one
# --------------------------------------------------------------------------------------------

AT_CLAUDE = re.compile(r"@claude\b", re.I)
RUN_LINK = re.compile(r"actions/runs/(\d+)")


def match_sessions(threads, sessions, runs, overrides):
    """Sets s["thread"], s["trigger"] (post id or None), s["created"], s["tracking"] (post ids)."""
    tracking = defaultdict(list)
    posts_by_id = {}
    for t in threads.values():
        for p in t["posts"]:
            posts_by_id[p["id"]] = (t["number"], p)
            if p["author"] == "claude[bot]":
                for rid in set(RUN_LINK.findall(p["body"])):
                    tracking[rid].append(p)
    for s in sessions:
        run = runs.get(s["run_id"])
        if not run or "created_at" not in run:
            die(f"no Actions run for session {s['file']}: run fetch_threads.py --runs")
        s["created"] = run["created_at"]
        s["event"] = run["event"]
        s["actor"] = run.get("triggering_actor") or run.get("actor")
        t0 = ts(run["created_at"])
        tc = sorted(tracking.get(s["run_id"], []), key=lambda p: p["created"])
        # the tracking comment is created when the run starts; later mentions of the run are
        # links from other comments, so take the first one created after the run started
        tc_first = [p for p in tc if ts(p["created"]) >= t0 - dt.timedelta(minutes=1)]
        s["tracking"] = [p["id"] for p in tc_first[:1]]
        ov = overrides.get(s["run_id"], {})
        thread = ov.get("thread")
        if thread is None and tc_first:
            thread = posts_by_id[tc_first[0]["id"]][0]
        s["thread"] = thread
        s["note"] = ov.get("note")
        s["trigger"] = None
        if thread is None:
            continue
        posts = threads[thread]["posts"]
        if "trigger" in ov:
            s["trigger"] = ov["trigger"]
            continue
        if s["event"] == "issues":
            s["trigger"] = posts[0]["id"]
            continue
        want = "review" if s["event"] == "pull_request_review" else "comment"
        best = None
        for p in posts:
            if p["kind"] != want or p["author"].endswith("[bot]") or not AT_CLAUDE.search(p["body"]):
                continue
            c = ts(p["created"])
            u = ts(p["updated"])
            fresh = t0 - dt.timedelta(minutes=30) <= c <= t0 + dt.timedelta(seconds=5)
            edited = t0 - dt.timedelta(minutes=3) <= u <= t0 + dt.timedelta(seconds=5)
            if not (fresh or edited):
                continue
            score = (p["author"] == s["actor"], c if fresh else u)
            if best is None or score > best[0]:
                best = (score, p)
        if best:
            s["trigger"] = best[1]["id"]


# --------------------------------------------------------------------------------------------
# Session events -> what is printed
# --------------------------------------------------------------------------------------------

BOILER = [
    ("skill instructions", re.compile(r"^Base directory for this skill:")),
    ("image-size notes", re.compile(r"^\[Image: original \d+x\d+")),
]
NOTES = [
    ("context summary", re.compile(r"^This session is being continued from a previous conversation"),
     "The session ran out of context here and continued from a summary that the harness wrote "
     "(left out; it is in the Zenodo logs)."),
    ("safety-classifier notice", re.compile(r"^Your response above was stopped by a safety classifier"),
     "A safety classifier stopped the reply above, and the harness asked the agent to go on."),
    ("output-limit notice", re.compile(r"^Output token limit hit"),
     "The reply above hit the output limit, and the harness asked the agent to go on."),
    ("cut-off notice", re.compile(r"^Your response above was cut off mid-stream"),
     "The reply above was cut off, and the harness asked the agent to go on."),
    ("interruption", re.compile(r"^\[Request interrupted by user\]"),
     "The request was interrupted here."),
]


def session_items(s, stats):
    """The printed stream of a session: replies, with the number of tool calls before each,
    and one-line notes in place of harness messages."""
    items = []
    calls = 0
    models = []
    result = None
    for e in s["events"]:
        k = e["kind"]
        if k == "session":
            models.append(e.get("model"))
        elif k == "tool_call":
            calls += 1
        elif k == "reply":
            items.append({"type": "reply", "text": e.get("text") or "", "calls_before": calls})
            calls = 0
        elif k == "prompt":
            t = e.get("text") or ""
            for name, rx in BOILER:
                if rx.search(t):
                    stats["left out: " + name] += 1
                    break
            else:
                for name, rx, note in NOTES:
                    if rx.search(t):
                        stats["noted: " + name] += 1
                        items.append({"type": "note", "text": note, "calls_before": calls})
                        calls = 0
                        break
                else:
                    stats["printed: other prompt"] += 1
                    items.append({"type": "prompt", "text": t, "calls_before": calls})
                    calls = 0
        elif k == "result":
            result = e
    s["models_seen"] = [m for m in models if m]
    s["result"] = result
    s["calls_after"] = calls
    return items


def shingles(text, k=8):
    w = re.findall(r"\w+", text.lower())
    return {" ".join(w[i:i + k]) for i in range(max(0, len(w) - k + 1))}


def repeats(text, other_sh, k=8):
    sh = shingles(text, k)
    if len(sh) < 3:
        return False
    return len(sh & other_sh) / len(sh) >= 0.8


# --------------------------------------------------------------------------------------------
# Markdown -> HTML
# --------------------------------------------------------------------------------------------

MATH_TOKEN = "\u2063MATH{}\u2063"
IMG_MD = re.compile(r"!\[((?:[^\[\]]|\[[^\]]*\])*)\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
IMG_HTML = re.compile(r"<img\b[^>]*>", re.I)
MEDIA_HTML = re.compile(r"<(video|source|picture|audio)\b[^>]*>", re.I)
ATTR = lambda name: re.compile(name + r"\s*=\s*(\"([^\"]*)\"|'([^']*)'|([^\s>]+))", re.I)
SRC, ALT = ATTR("src"), ATTR("alt")
FENCE = re.compile(r"^( {0,3})(`{3,}|~{3,})")


def _attr(rx, tag):
    m = rx.search(tag)
    return (m.group(2) or m.group(3) or m.group(4) or "") if m else ""


def image_text(alt, url, as_html=False):
    """An image becomes "[image: caption]" (or "[image]" without one), linked to the image.
    Raw-HTML images in posts become HTML, because Markdown is not parsed inside HTML blocks."""
    url = (url or "").strip()
    alt = re.sub(r"\s+", " ", alt or "").strip()
    if SPINNER in url:
        return "[progress spinner]"
    label = "image" if not alt or alt.lower() in ("image", "img") else f"image: {alt}"
    if as_html:
        lab = html.escape(f"[{label}]")
        return f'<a href="{html.escape(url, quote=True)}">{lab}</a>' if url else lab
    lab = "\\[" + re.sub(r"([\\\[\]])", r"\\\1", label) + "\\]"
    if not url:
        return lab
    return f"[{lab}](<{url}>)" if re.search(r"[\s()]", url) else f"[{lab}]({url})"


def split_code(md):
    """Split Markdown into (is_code, text) chunks: fenced blocks and inline code are code."""
    out = []
    # lossless: every line keeps its "\n", so "".join(chunks) == md (split on "\n" only)
    parts = md.split("\n")
    lines = [s + "\n" for s in parts[:-1]] + [parts[-1]]
    buf, code, fence = [], [], None
    for line in lines:
        bare = line[:-1] if line.endswith("\n") else line
        if fence is None:
            m = FENCE.match(bare)
            if m:
                if buf:
                    out.append((False, "".join(buf)))
                    buf = []
                fence = m.group(2)
                code = [line]
            else:
                buf.append(line)
        else:
            code.append(line)
            if re.match(r"^ {0,3}" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}\s*$", bare):
                out.append((True, "".join(code)))
                fence, code = None, []
    if fence is not None:
        out.append((True, "".join(code)))
    if buf:
        out.append((False, "".join(buf)))
    # inline code spans inside prose chunks
    final = []
    for is_code, text in out:
        if is_code:
            final.append((True, text))
            continue
        pos = 0
        for m in re.finditer(r"(`+)(?!`)(.+?)(?<!`)\1(?!`)", text, re.S):
            if m.start() > pos:
                final.append((False, text[pos:m.start()]))
            final.append((True, m.group(0)))
            pos = m.end()
        if pos < len(text):
            final.append((False, text[pos:]))
    return final


class Renderer:
    def __init__(self):
        import cmarkgfm
        from cmarkgfm.cmark import Options
        import emoji as emoji_lib
        from markdown_it import MarkdownIt
        from mdit_py_plugins.tasklists import tasklists_plugin
        self.cmarkgfm, self.Options = cmarkgfm, Options
        self.emoji = emoji_lib
        self.mdit = (MarkdownIt("gfm-like", {"breaks": True, "html": False, "linkify": True})
                     .use(tasklists_plugin))
        self.math = []  # (tex, display)
        self.stats = Counter()

    # math --------------------------------------------------------------------------------
    def _math(self, tex, display):
        self.math.append((tex, display))
        return MATH_TOKEN.format(len(self.math) - 1)

    def protect_math(self, prose):
        # $$...$$ (display), then $`...`$, then $...$ with pandoc's rules
        prose = re.sub(r"\$\$(.+?)\$\$", lambda m: self._math(m.group(1).strip(), True), prose, flags=re.S)
        prose = re.sub(r"(?<![\\$\w])\$(?=[^\s$\d])((?:\\\$|[^$\n])+?)(?<=[^\s\\])\$(?![\w$])",
                       lambda m: self._math(m.group(1), False) if _mathy(m.group(1)) else m.group(0), prose)
        return prose

    def preprocess(self, md, images=True, html_ok=False):
        md = md.replace("\r\n", "\n").replace("\r", "\n")
        chunks = split_code(md)
        out = []
        for is_code, text in chunks:
            if is_code:
                m = re.match(r"^( {0,3})(`{3,}|~{3,})\s*math\s*\n(.*?)\n\s*\2\s*$", text, re.S)
                if m:
                    out.append("\n" + self._math(m.group(3), True) + "\n")
                    continue
                m2 = re.match(r"^\$?`(.+)`\$?$", text, re.S)
                out.append(text)
                continue
            if images:
                text = IMG_MD.sub(lambda m: image_text(m.group(1), m.group(2)), text)
                text = IMG_HTML.sub(lambda m: image_text(_attr(ALT, m.group(0)), _attr(SRC, m.group(0)),
                                                         as_html=html_ok), text)
                text = MEDIA_HTML.sub(lambda m: f"[{m.group(1).lower()}]({_attr(SRC, m.group(0))})"
                                      if _attr(SRC, m.group(0)) else "", text)
            text = self.emoji.emojize(text, language="alias")
            text = self.protect_math(text)
            out.append(text)
        # $`...`$ inline math wraps a code span: rejoin "$" + code + "$"
        joined = "".join(out)
        joined = re.sub(r"\$`([^`\n]+)`\$", lambda m: self._math(m.group(1), False), joined)
        return joined

    def post_html(self, md):
        """GitHub post: GFM with hard line breaks and GitHub's subset of raw HTML."""
        src = self.preprocess(md, html_ok=True)
        opts = self.Options.CMARK_OPT_UNSAFE | self.Options.CMARK_OPT_HARDBREAKS | self.Options.CMARK_OPT_FOOTNOTES
        out = self.cmarkgfm.github_flavored_markdown_to_html(src, options=opts)
        return sanitize(out, self.stats)

    def reply_html(self, md):
        """Agent reply (terminal text): Markdown, raw HTML printed as text."""
        src = self.preprocess(md, images=True)
        return sanitize(self.mdit.render(src), self.stats)


def _mathy(s):
    """Inline $...$ is math only if it looks like TeX, not prices ("$5 and $10")."""
    return bool(re.search(r"\\[A-Za-z]+|[\^_{}]|^[A-Za-z]$|[=<>]", s)) and not re.search(r"\s{2,}", s)


ALLOWED = {"a", "abbr", "b", "blockquote", "br", "code", "dd", "del", "details", "div", "dl", "dt",
           "em", "h1", "h2", "h3", "h4", "h5", "h6", "hr", "i", "input", "ins", "kbd", "li", "mark",
           "ol", "p", "pre", "q", "s", "samp", "section", "small", "span", "strike", "strong",
           "sub", "summary", "sup", "table", "tbody", "td", "tfoot", "th", "thead", "tr", "tt",
           "u", "ul", "var", "caption", "colgroup", "col", "center", "font", "figure", "figcaption",
           "cite", "dfn", "ruby", "rt", "rp", "wbr", "bdi", "bdo", "time"}
DROP = {"script", "style", "iframe", "object", "embed", "form", "button", "select", "textarea",
        "svg", "math", "link", "meta", "base", "head", "title", "noscript", "frame", "frameset",
        "canvas", "map", "area"}
KEEP_ATTR = {"href", "colspan", "rowspan", "align", "type", "checked", "disabled", "open",
             "start", "title", "class", "id"}


def sanitize(fragment, stats):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(f"<div>{fragment}</div>", "lxml")
    root = soup.div
    for tag in list(root.find_all(True)):
        if tag.decomposed if hasattr(tag, "decomposed") else False:
            continue
        name = tag.name
        if name in DROP:
            stats["dropped " + name] += 1
            tag.decompose()
            continue
        if name not in ALLOWED:
            tag.unwrap()
            continue
        if name == "pre" and tag.get("lang") and tag.find("code") is not None:
            # cmark-gfm writes a fence's language as <pre lang="x">: keep it as the code's class
            tag.find("code")["class"] = ["language-" + str(tag["lang"]).split()[0]]
        for a in list(tag.attrs):
            if a not in KEEP_ATTR or a.startswith("on"):
                del tag.attrs[a]
        if name == "a":
            href = tag.get("href", "")
            if href.lower().startswith(("javascript:", "data:", "vbscript:")):
                del tag.attrs["href"]
        if name == "details":
            tag["open"] = ""
        if name == "input" and tag.get("type") != "checkbox":
            tag.decompose()
            continue
        if name in ("h1", "h2", "h3", "h4", "h5", "h6"):
            # headings inside posts must not become PDF bookmarks or break the outline
            tag.name = "div"
            tag["class"] = f"ph ph{name[1]}"
        if name in ("div", "span", "p", "code", "pre", "table", "td", "th", "section", "li", "ul", "ol"):
            cls = tag.get("class")
            if cls and name != "div":
                keep = [c for c in (cls if isinstance(cls, list) else [cls]) if c.startswith(("language-", "task-list", "contains-task", "footnote"))]
                if keep:
                    tag["class"] = keep
                else:
                    del tag.attrs["class"]
        if "id" in tag.attrs and name != "div":
            del tag.attrs["id"]
    # GitHub alerts ("> [!WARNING]"): a label in place of the marker
    for bq in root.find_all("blockquote"):
        p = bq.find("p")
        first = p.contents[0] if p is not None and p.contents else None
        m = re.match(r"\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]", str(first)) if isinstance(first, str) else None
        if m:
            first.replace_with(str(first)[m.end():])
            lab = soup.new_tag("strong")
            lab["class"] = "alert"
            lab.string = m.group(1).capitalize()
            p.insert(0, lab)
            stats["GitHub alerts labelled"] += 1
    # review suggestions ("```suggestion"): say what the block is; an empty one removes the lines
    for code in root.select("pre > code.language-suggestion"):
        pre = code.parent
        note = soup.new_tag("div")
        note["class"] = "sugg"
        if code.get_text().strip():
            note.string = "Suggested change (replaces the lines above):"
            pre.insert_before(note)
        else:
            note.string = "Suggested change: remove the lines above."
            pre.replace_with(note)
        stats["review suggestions labelled"] += 1
    return root.decode_contents()


# --------------------------------------------------------------------------------------------
# Main assembly
# --------------------------------------------------------------------------------------------

def private_terms(path):
    if not path:
        return []
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#") and "\t" in line:
            cat, val = line.split("\t", 1)
            out.append((cat.strip(), val.strip()))
    return out


def discovered_values(threads, sessions, skip):
    """Private values the ZIP's redaction removed from its copies of the GitHub text."""
    corpus = "\n\u0000\n".join([t["title"] for t in threads.values()]
                               + [p["body"] for t in threads.values() for p in t["posts"]]
                               + [p.get("diff_hunk", "") for t in threads.values() for p in t["posts"]])
    texts = []
    for s in sessions:
        for e in s["events"]:
            for k in ("text", "output"):
                v = e.get(k)
                if isinstance(v, str) and "[REDACTED" in v:
                    texts.append(v)
            if e["kind"] == "tool_call":
                inp = e.get("input")
                vals = [inp] if isinstance(inp, str) else list((inp or {}).values()) if isinstance(inp, dict) else []
                for v in vals:
                    if isinstance(v, str) and "[REDACTED" in v:
                        texts.append(v)
    found = redact.find_redacted_values(texts, corpus)
    keep = []
    for (cat, val), n in found.items():
        if any(re.search(rx, val) for rx in skip.get("patterns", [])):
            continue
        if any(re.search(rx, cat) for rx in skip.get("categories", [])):
            continue
        if re.search(r"<[^>]+>", val):  # placeholders such as user:<code>
            continue
        nice = re.sub(r"^by review: ", "", cat)
        keep.append((nice, val))
    return keep


def _anchors(o):
    """An omission's start and end as regular expressions: "start"/"end" are patterns,
    "start_text"/"end_text" literal text that begins a line."""
    start = o.get("start") or ("^" + re.escape(o["start_text"]) if o.get("start_text") else None)
    end = o.get("end") or ("^" + re.escape(o["end_text"]) if o.get("end_text") else None)
    return start, end


def line_sha(line):
    """An anchor that names a line without repeating it: the first 12 hex digits of the SHA-256
    of the line, stripped (config.json would otherwise print what the PDF leaves out)."""
    return hashlib.sha256(line.strip().encode("utf-8")).hexdigest()[:12]


def _line_at(body, sha, start_at=0):
    """Offset of the first line at or after start_at whose line_sha is sha, or None."""
    off = 0
    for line in body.split("\n"):
        if off >= start_at and line_sha(line) == sha:
            return off
        off += len(line) + 1
    return None


def cut(text, o, what):
    """The text with the omission's passage replaced by its note (the whole text if "whole").
    The passage runs from its start line up to, not including, its end line (or to the end)."""
    note = o.get("note") or CONTRIB_NOTE
    start, end = _anchors(o)
    if o.get("whole") or not (start or o.get("start_sha")):
        return f"*[{note}]*"
    body = text.replace("\r\n", "\n")
    if o.get("start_sha"):
        a0 = _line_at(body, o["start_sha"])
        if a0 is None:
            die(f"omission start not found in {what}")
        a_start, a_end = a0, a0 + 1
    else:
        a = re.search(start, body, re.M)
        if not a:
            die(f"omission start not found in {what}")
        a_start, a_end = a.start(), a.end()
    if o.get("end_sha"):
        stop = _line_at(body, o["end_sha"], a_end)
        if stop is None:
            die(f"omission end not found in {what}")
    elif end:
        b = re.search(end, body[a_end:], re.M)
        if not b:
            die(f"omission end not found in {what}")
        stop = a_end + b.start()
    else:
        stop = len(body)
    return body[:a_start] + f"\n\n*[{note}]*\n\n" + body[stop:]


def apply_omissions(threads, omissions, stats, skip=()):
    """Leaves out passages that looked up a private individual's details, and discussions of
    whether a named person earned authorship (config.json, "omissions"). Session replies are
    handled by apply_session_omissions."""
    posts = {p["id"]: (t["number"], p) for t in threads.values() for p in t["posts"]}
    for o in omissions:
        if "post" not in o or o["post"] in skip:   # skip: posts of threads left out by an option
            continue
        if o["post"] not in posts:
            die(f"omission for unknown post {o['post']}")
        n, p = posts[o["post"]]
        p["body"] = cut(p["body"], o, o["post"])
        p["omitted"] = True
        stats[f"#{n} {p['kind']} {p['id']}: {o.get('note') or CONTRIB_NOTE}"] += 1


def apply_session_omissions(sessions, omissions, stats):
    """The same for session replies: {"session": run id, "reply": k (1-based, among the
    session's replies)} with "whole" or anchors, or {"session": run id, "replies": "all"}."""
    by_run = {s["run_id"]: s for s in sessions}
    for o in omissions:
        if "session" not in o:
            continue
        s = by_run.get(o["session"])
        if s is None:
            die(f"omission for unknown session {o['session']}")
        replies = [it for it in s["items"] if it["type"] == "reply"]
        if o.get("replies") == "all":
            targets = replies
        else:
            ks = o["reply"] if isinstance(o["reply"], list) else [o["reply"]]
            if any(not 1 <= k <= len(replies) for k in ks):
                die(f"omission for a reply that does not exist in session {o['session']}")
            targets = [replies[k - 1] for k in ks]
        for it in targets:
            whole = o.get("replies") == "all" or o.get("whole") or not (_anchors(o)[0] or o.get("start_sha"))
            it["text"] = cut(it["text"], o, f"session {o['session']}")
            it["omitted"] = "whole" if whole else "part"
        stats[f"session {o['session']}: {len(targets)} repl{'y' if len(targets) == 1 else 'ies'}"] += 1


def authors_only(threads, stats):
    """--authors-only: posts by people other than the four authors are replaced by a note."""
    for t in threads.values():
        for p in t["posts"]:
            login = p["author"]
            if login in AUTHOR_LOGINS or login in AGENT_LOGINS or login.endswith("[bot]"):
                continue
            p["body"] = ("*[Left out of this build: a post by a person other than the authors. "
                         "It is on GitHub at the link above.]*")
            p["omitted"] = True
            p["not_author"] = True
            stats["posts by people other than the authors"] += 1


def parse_numbers(spec):
    """"26,27,40-43" -> {26, 27, 40, 41, 42, 43}"""
    out = set()
    for part in (spec or "").split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            lo, hi = part.split("-")
            out.update(range(int(lo), int(hi) + 1))
        else:
            out.add(int(part))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="/tmp/si_part2_cache", type=Path)
    ap.add_argument("--zip", required=True, type=Path, help="unpacked session-log ZIP")
    ap.add_argument("--private-terms", help="file of extra private values (never committed)")
    ap.add_argument("--out", default=str(PAPER / "si_part2.pdf"))
    ap.add_argument("--work", default=None, help="keep the HTML and text here")
    ap.add_argument("--threads", default=None, help="only these thread numbers (for drafts), e.g. 1-20,97")
    ap.add_argument("--html-only", action="store_true")
    ap.add_argument("--leave-out-threads", default=None, metavar="LIST",
                    help="leave these whole threads out, e.g. 26,27,40-43 (with their sessions); "
                         "the title page and guide say so")
    ap.add_argument("--authors-only", action="store_true",
                    help="print only the four authors' posts among people's posts; each other "
                         "person's post becomes a one-line note with its link")
    a = ap.parse_args()
    if (a.leave_out_threads or a.authors_only) and Path(a.out).resolve() == (PAPER / "si_part2.pdf").resolve():
        die("--leave-out-threads and --authors-only are not used for paper/si_part2.pdf yet: give --out")

    d = load_cache(a.cache)
    sessions = load_sessions(a.zip)
    config = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
    threads_all = build_threads(d)

    # cutoff: threads opened and posts made through 28 Dec 2026; the one session in the ZIP
    # started after it keeps its trigger comment and the tracking comment it posted
    overrides = config.get("session_overrides", {})
    match_sessions(threads_all, sessions, d["runs"], overrides)
    keep_ids = set()
    for s in sessions:
        if s["trigger"]:
            keep_ids.add(s["trigger"])
        keep_ids.update(s["tracking"])
    threads = {}
    late_posts = []
    for n, t in threads_all.items():
        if t["created"] >= CUTOFF:
            continue
        posts = []
        for p in t["posts"]:
            if p["created"] < CUTOFF:
                posts.append(p)
            elif p["id"] in keep_ids:
                posts.append(p)
                late_posts.append((n, p["id"], p["created"]))
        t["posts"] = posts
        threads[n] = t

    # ---- build options (not used for paper/si_part2.pdf yet) ---------------------------------
    left_out = parse_numbers(a.leave_out_threads)
    unknown = sorted(left_out - set(threads))
    if unknown:
        die(f"--leave-out-threads: no such threads {unknown}")
    build_options = {"left_out_threads": sorted(left_out), "authors_only": a.authors_only,
                     "left_out_posts": sum(len(threads[n]["posts"]) for n in left_out)}
    skip_posts = {p["id"] for n in left_out for p in threads[n]["posts"]}
    for n in left_out:
        del threads[n]

    # ---- privacy ----------------------------------------------------------------------------
    stats = Counter()
    apply_omissions(threads, config.get("omissions", []), stats, skip=skip_posts)
    if a.authors_only:
        authors_only(threads, stats)
    R = redact.Redactor(extra_values=private_terms(a.private_terms))
    found = discovered_values(threads, sessions, config.get("discovery_skip", {}))
    R.add_values(found)
    for t in threads.values():
        t["title"] = R.redact(t["title"], f"#{t['number']} title")
        for p in t["posts"]:
            loc = f"#{t['number']} {p['kind']}"
            p["body"] = R.redact(p["body"], loc)
            if p.get("diff_hunk"):
                p["diff_hunk"] = R.redact(p["diff_hunk"], loc + " (diff hunk)")
            if p.get("path"):
                p["path"] = R.redact(p["path"], loc + " (path)")
    R_sessions = redact.Redactor(extra_values=private_terms(a.private_terms))
    R_sessions.add_values(found)

    # ---- sessions: printed items --------------------------------------------------------------
    sstats = Counter()
    for s in sessions:
        s["items"] = session_items(s, sstats)
    apply_session_omissions(sessions, config.get("omissions", []), stats)
    for s in sessions:
        for it in s["items"]:
            if it["type"] in ("reply", "prompt"):
                it["text"] = R_sessions.redact(it["text"], f"session {s['run_id']}")
    sessions.sort(key=lambda s: (s["created"], s["run_id"]))
    for k, s in enumerate(sessions, 1):
        s["label"] = f"S{k}"
    # sessions placed in a thread that is left out go with it (their labels stay the same)
    build_options["left_out_sessions"] = sum(1 for s in sessions if s["thread"] in left_out)
    sessions = [s for s in sessions if s["thread"] not in left_out]
    posts_by_id = {p["id"]: (t["number"], p) for t in threads.values() for p in t["posts"]}
    # replies that only repeat a comment: printed once, in the comment
    for s in sessions:
        others = []
        for pid in s["tracking"]:
            if pid in posts_by_id:
                others.append(posts_by_id[pid][1])
        if s["thread"] in threads:
            t_end = ts(s["created"]) + dt.timedelta(hours=3)
            for p in threads[s["thread"]]["posts"]:
                if p["author"].endswith("[bot]") and ts(s["created"]) <= ts(p["created"]) <= t_end and p not in others:
                    others.append(p)
        trig = posts_by_id.get(s["trigger"], (None, None))[1] if s["trigger"] else None
        osh = [(p, shingles(p["body"])) for p in others]
        if trig:
            osh.append((trig, shingles(trig["body"])))
        seen = []
        for it in s["items"]:
            if it["type"] not in ("reply", "prompt"):
                continue
            for p, sh in osh:
                if repeats(it["text"], sh):
                    it["repeat_of"] = p["id"]
                    sstats["replies printed once (repeat a comment)"] += 1
                    break
            else:
                ish = shingles(it["text"])
                if len(ish) >= 3 and any(len(ish & o) / len(ish) >= 0.95 for o in seen):
                    it["repeat_of"] = "earlier"
                    sstats["replies printed once (repeat an earlier reply)"] += 1
                else:
                    seen.append(ish)

    # ---- assemble -----------------------------------------------------------------------------
    only = parse_numbers(a.threads) if a.threads else None
    config = dict(config, build_options=build_options)
    from si2_html import render_document
    work = Path(a.work) if a.work else Path(tempfile.mkdtemp(prefix="si2-"))
    work.mkdir(parents=True, exist_ok=True)
    info = render_document(threads, sessions, d, R, R_sessions, stats, sstats, late_posts, only,
                           work, Path(a.out), config, html_only=a.html_only)
    print(json.dumps(info, indent=1)[:3000])


if __name__ == "__main__":
    main()
