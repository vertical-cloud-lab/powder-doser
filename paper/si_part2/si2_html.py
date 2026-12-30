"""HTML layout, printing and checks for SI Part 2 (used by build_si_part2.py)."""
import datetime as dt
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import build_si_part2 as B
import redact

HERE = Path(__file__).resolve().parent
FOOTER_TITLE = "SI Part 2: design discussion and AI sessions"
AUTHOR_LOGINS = B.AUTHOR_LOGINS

CSS = r"""
@page { size: A4; margin: 13mm 13mm 14mm 13mm; }
/* DejaVu before any CJK font: Chrome can embed Noto Sans CJK (an OpenType collection) only as Type 3,
   and its bold face otherwise supplies bold box-drawing characters; Droid Sans Fallback covers CJK */
html { font-family: "Noto Sans", "Noto Sans Symbols", "Noto Sans Symbols2", "Noto Sans Math", "Noto Emoji", "DejaVu Sans", "Droid Sans Fallback", sans-serif;
       font-size: 8.6pt; line-height: 1.3; color: #111; font-synthesis: none; overflow-wrap: break-word; }
body { margin: 0; }
a { color: #0b4f9c; text-decoration: none; }
code, pre, kbd, samp, tt, .mono { font-family: "Noto Sans Mono", "DejaVu Sans Mono", "Noto Sans Symbols2", "Noto Emoji", "DejaVu Sans", "Droid Sans Fallback", monospace; }
code { font-size: 0.9em; background: #f1f1f1; padding: 0 0.15em; overflow-wrap: anywhere; }
pre { font-size: 7.3pt; line-height: 1.22; background: #f5f5f5; border: 0.4pt solid #ddd; padding: 2.5pt 4pt; margin: 3pt 0;
      white-space: pre-wrap; overflow-wrap: anywhere; word-break: break-word; }
pre code { background: none; padding: 0; font-size: 1em; }
p { margin: 0 0 3.5pt 0; }
ul, ol { margin: 0 0 3.5pt 0; padding-left: 15pt; }
ul { list-style-type: "\2022\00A0\00A0"; }
ul ul { list-style-type: "\25E6\00A0\00A0"; }
ul ul ul { list-style-type: "\2023\00A0\00A0"; }
li { margin: 0; }
li > p { margin: 0; }
blockquote { margin: 2pt 0 4pt 0; padding: 0 0 0 6pt; border-left: 2pt solid #c8c8c8; color: #333; }
table { border-collapse: collapse; margin: 3pt 0 4pt 0; font-size: 0.92em; max-width: 100%; }
th, td { border: 0.4pt solid #bbb; padding: 1pt 3pt; vertical-align: top; overflow-wrap: break-word; }
/* words in table text stay whole (tables that are too wide shrink first); links and code may break anywhere */
td a, th a, td code, th code { overflow-wrap: anywhere; }
.sugg { font-size: 7.6pt; color: #555; margin: 2pt 0 0 0; }
strong.alert { text-transform: uppercase; font-size: 0.9em; letter-spacing: 0.02em; }
th { background: #eef0f3; }
hr { border: none; border-top: 0.5pt solid #ccc; margin: 4pt 0; }
details > summary { font-weight: 600; list-style: none; }
details > summary::before { content: "\25B8\00A0"; }
img { display: none; }
.ph { font-weight: 700; margin: 4pt 0 2pt 0; }
.ph1 { font-size: 1.18em; } .ph2 { font-size: 1.1em; } .ph3 { font-size: 1.04em; } .ph4, .ph5, .ph6 { font-size: 1em; }
.katex { font-size: 1.05em; }
.katex-display { margin: 3pt 0; overflow: hidden; }
.math-fallback { font-family: "Noto Sans Mono", monospace; color: #444; }
/* document structure */
h1.part { font-size: 15pt; margin: 0 0 6pt 0; page-break-before: always; break-before: page; }
h2.thread { font-size: 11.5pt; margin: 12pt 0 2pt 0; padding: 3pt 5pt; background: #e9eef6; border-left: 3.5pt solid #3b5b8c;
            break-after: avoid; page-break-after: avoid; }
h2.thread .tn { color: #3b5b8c; }
.tmeta { font-size: 7.6pt; color: #444; margin: 0 0 5pt 0; padding: 0 5pt; break-after: avoid; break-inside: avoid; }
.post { margin: 0 0 5pt 0; padding: 2pt 5pt 1pt 6pt; border-left: 2.6pt solid #2f6fdc; }
.post.agent { border-left: 2.6pt solid #a3a8b0; background: #f4f5f7; }
.post.trigger { border-left: 2.6pt solid #c2410c; }
.post.omitted .body { color: #555; }
.hdr { font-size: 7.6pt; color: #333; margin: 0 0 1.5pt 0; break-after: avoid; page-break-after: avoid; break-inside: avoid; }
.hdr .who { font-weight: 700; color: #111; font-size: 8.2pt; }
.tag { font-size: 6.4pt; font-weight: 700; letter-spacing: 0.03em; padding: 0 2.5pt; vertical-align: 0.5pt; }
.tag.human { color: #fff; background: #2f6fdc; }
.tag.agent { color: #fff; background: #6b7280; }
.tag.trig { color: #fff; background: #c2410c; }
.tag.addr { color: #7c2d12; background: #fde6d4; }
.ctx { font-size: 7.2pt; color: #555; margin: 1pt 0 2pt 0; }
.ctx pre { font-size: 6.6pt; background: #fafafa; margin: 1pt 0; }
.session { margin: 1pt 0 6pt 14pt; padding: 2pt 6pt 2pt 7pt; border: 0.6pt solid #e0a370; border-left: 3pt solid #c2410c;
           background: #fff8f2; }
h3.sh { font-size: 8.8pt; margin: 1pt 0 1pt 0; color: #7c2d12; break-after: avoid; page-break-after: avoid; }
.smeta { font-size: 7.4pt; color: #444; margin: 0 0 3pt 0; break-inside: avoid; break-after: avoid; }
.reply { margin: 0 0 3pt 0; padding: 0 0 2pt 0; border-bottom: 0.4pt solid #f1dcc9; }
.reply:last-child { border-bottom: none; }
.rl { display: inline; font-size: 6.8pt; color: #9a3412; font-weight: 600; margin: 0 4pt 0 0; }
.rl + p { display: inline; }
.rl + p + * { margin-top: 2pt; }
li:has(> input[type=checkbox]) { list-style: none; margin-left: -11pt; }
li > input[type=checkbox] { margin: 0 3pt 0 0; vertical-align: -1pt; }
.snote { font-size: 7.4pt; color: #6b3a1f; font-style: italic; margin: 0 0 3pt 0; }
.send { font-size: 7pt; color: #6b3a1f; margin: 1pt 0 0 0; }
/* front matter */
.title-page { text-align: left; padding-top: 30mm; }
.title-page .t1 { font-size: 21pt; font-weight: 700; line-height: 1.2; margin-bottom: 10pt; color: #1b2a44; }
.title-page .t2 { font-size: 11pt; margin-bottom: 4pt; }
.title-page .t3 { font-size: 10pt; color: #333; margin-bottom: 14pt; }
.title-page .t4 { font-size: 9pt; line-height: 1.45; margin-top: 10pt; max-width: 165mm; }
.title-page table.counts { font-size: 9pt; margin-top: 10pt; }
.title-page table.counts td { border: none; padding: 1pt 10pt 1pt 0; }
.guide { font-size: 8.4pt; line-height: 1.33; }
.guide h1 { font-size: 14pt; margin: 0 0 5pt 0; }
.guide h4 { font-size: 9pt; margin: 5pt 0 1.5pt 0; }
.guide p, .guide li { margin-bottom: 2pt; }
.legend { margin: 3pt 0 4pt 0; }
table.toc { width: 100%; font-size: 7.6pt; border-collapse: collapse; }
table.toc td, table.toc th { border: none; border-bottom: 0.3pt solid #e2e2e2; padding: 0.6pt 3pt; }
table.toc th { background: none; text-align: left; border-bottom: 0.6pt solid #888; }
table.toc td.pg, table.toc th.pg { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
table.toc td.n { white-space: nowrap; color: #3b5b8c; font-weight: 600; }
table.toc td.num, table.toc th.num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
table.toc td.d, table.toc th.d { white-space: nowrap; font-variant-numeric: tabular-nums; }
table.toc td, table.toc th { overflow-wrap: normal; }
.break { break-before: page; page-break-before: always; }
"""

KATEX_JS = r"""
const katex = require(process.env.KATEX_MODULE || "katex");
let data = "";
process.stdin.on("data", c => data += c);
process.stdin.on("end", () => {
  const items = JSON.parse(data);
  const out = items.map(([tex, display]) => {
    try { return katex.renderToString(tex, {displayMode: display, throwOnError: true, output: "html", strict: "ignore", trust: false}); }
    catch (e) { return null; }
  });
  process.stdout.write(JSON.stringify(out));
});
"""


def esc(s):
    return html.escape(s or "", quote=True)


def is_agent(login):
    return login in B.AGENT_LOGINS or login.endswith("[bot]")


def agent_name(login):
    return B.AGENT_LOGINS.get(login, "bot")


def short_url(u):
    return re.sub(r"^https?://(www\.)?", "", u or "")


def katex_render(math, work):
    """KaTeX HTML for each (tex, display), or None where KaTeX fails."""
    if not math:
        return [], None
    kdir = os.environ.get("KATEX_DIR")
    mod = None
    for cand in ([Path(kdir)] if kdir else []) + [Path("/tmp/si2/node/node_modules/katex")]:
        if (cand / "package.json").exists():
            mod = cand
            break
    if mod is None:
        try:
            out = subprocess.run(["node", "-e", "console.log(require.resolve('katex/package.json'))"],
                                 capture_output=True, text=True, check=True).stdout.strip()
            mod = Path(out).parent
        except Exception:
            B.die("KaTeX not found: npm install katex, and set KATEX_DIR to its folder")
    js = work / "katex_render.js"
    js.write_text(KATEX_JS)
    r = subprocess.run(["node", str(js)], input=json.dumps(math), capture_output=True, text=True,
                       env=dict(os.environ, KATEX_MODULE=str(mod)))
    if r.returncode != 0:
        B.die(f"KaTeX failed: {r.stderr[:500]}")
    return json.loads(r.stdout), mod


def fill_math(htm, rendered, math):
    def f(m):
        k = int(m.group(1))
        out = rendered[k] if k < len(rendered) else None
        tex, display = math[k]
        if out is None:
            t = esc(("$$" if display else "$") + tex + ("$$" if display else "$"))
            return f'<span class="math-fallback">{t}</span>'
        return out
    return re.sub("⁣MATH(\\d+)⁣", f, htm)


def person(login, users):
    name = (users.get(login) or {}).get("name")
    return name


def long_date(iso):
    """2026-04-23T20:27:00Z -> 23 April 2026"""
    d = dt.datetime.strptime(iso[:10], "%Y-%m-%d")
    return f"{d.day} {d.strftime('%B')} {d.year}"


def render_document(threads, sessions, d, R, R_sessions, omit_stats, sstats, late_posts, only, work, out_pdf,
                    config, html_only=False):
    users = d["users"]
    rend = B.Renderer()
    order = sorted(threads.values(), key=lambda t: (t["created"], t["number"]))
    if only:
        order = [t for t in order if t["number"] in only]
    # sessions by trigger post, by thread (deleted trigger), and unplaced
    by_trigger = defaultdict(list)
    loose = defaultdict(list)
    unplaced = []
    for s in sessions:
        if s["thread"] is None or s["thread"] not in threads:
            unplaced.append(s)
        elif s["trigger"]:
            by_trigger[s["trigger"]].append(s)
        else:
            loose[s["thread"]].append(s)
    tracking_of = {}
    for s in sessions:
        for pid in s["tracking"]:
            tracking_of[pid] = s
    counts = Counter()
    persons = Counter()

    def session_html(s, trigger_post):
        sid = s["label"]
        models = [m for m in (s["models_used"] or "").split(";") if m] or s.get("models_seen") or [s["starting_model"]]
        start = B.model_name(s["starting_model"])
        others = [B.model_name(m) for m in models if m != s["starting_model"]]
        mtxt = start + (f" (also {', '.join(others)})" if others else "")
        res = s.get("result") or {}
        dur = ""
        if res.get("duration_ms"):
            sec = int(res["duration_ms"] / 1000)
            dur = f" · ran {sec // 60} min {sec % 60} s" if sec >= 60 else f" · ran {sec} s"
        n_rep = sum(1 for it in s["items"] if it["type"] == "reply")
        bits = [f'<div class="session" id="{sid}">',
                f'<h3 class="sh">Session {sid} · Claude Code · {esc(mtxt)} · started {B.fmt_time(s["created"], True)}</h3>',
                f'<div class="smeta">Run <a href="{esc(s["run_url"])}">{esc(s["run_id"])}</a> · '
                f'{s["n_tool_calls"]} tool call{"" if s["n_tool_calls"] == 1 else "s"} · {n_rep} repl{"y" if n_rep == 1 else "ies"}{dur}'
                + (f' · ended with an error' if res.get("is_error") else "")
                + (' · started by the post above' if trigger_post else "")
                + f' · log file {esc(s["file"])}</div>']
        if s.get("note") or not trigger_post:
            note = s.get("note") or "The comment that started this session is no longer on GitHub (it was deleted)."
            bits.append(f'<div class="snote">{esc(note)}</div>')
        k = 0
        items = s["items"]
        i = 0
        while i < len(items):
            it = items[i]
            calls = it["calls_before"]
            ctext = f" · after {calls} tool call{'s' if calls != 1 else ''}" if calls else ""
            if it["type"] == "note":
                bits.append(f'<div class="snote">{esc(it["text"])}{esc(ctext)}</div>')
                i += 1
                continue
            if it.get("omitted") == "whole":
                # a run of replies left out whole: one line
                j, n_calls = i, 0
                while j < len(items) and items[j].get("omitted") == "whole":
                    n_calls += items[j]["calls_before"]
                    j += 1
                first, k = k + 1, k + (j - i)
                rng = f"Reply {first}" if j - i == 1 else f"Replies {first}–{k}"
                note = re.sub(r"^\*\[(.*)\]\*$", r"\1", it["text"].strip())
                bits.append(f'<div class="reply"><span class="rl">{esc(rng)}</span>'
                            f'<div class="snote">[{esc(note)}]</div></div>')
                counts["replies left out (contributions)"] += j - i
                i = j
                continue
            i += 1
            k += 1
            label = ("Reply" if it["type"] == "reply" else "Message") + f" {k}{ctext}"
            if it.get("repeat_of"):
                where = "an earlier reply" if it["repeat_of"] == "earlier" else "the comment by the agent in this thread"
                bits.append(f'<div class="reply"><span class="rl">{esc(label)}</span>'
                            f'<div class="snote">Repeats {where}; printed once.</div></div>')
                counts["replies printed once"] += 1
                continue
            body = rend.reply_html(it["text"])
            if len(it["text"]) >= 19990:
                body += '<div class="snote">[The Zenodo logs cut this reply at 20,000 characters.]</div>'
            bits.append(f'<div class="reply"><span class="rl">{esc(label)}</span>{body}</div>')
            counts["replies printed"] += 1
        if s.get("calls_after"):
            bits.append(f'<div class="send">Then {s["calls_after"]} tool call{"s" if s["calls_after"] != 1 else ""} after the last reply.</div>')
        bits.append("</div>")
        counts["sessions placed"] += 1
        return "\n".join(bits)

    def post_html(t, p):
        login = p["author"]
        agent = is_agent(login)
        sess = by_trigger.get(p["id"], [])
        cls = "post " + ("agent" if agent else "human") + (" trigger" if sess else "") + (" omitted" if p.get("omitted") else "")
        name = person(login, users)
        who = f'<span class="who">{esc(login)}</span>'
        if agent:
            who += f' <span class="tag agent">AGENT</span> {esc(agent_name(login))}'
        else:
            who += (f" ({esc(name)})" if name and name.lower() != login.lower() else "") + ' <span class="tag human">PERSON</span>'
        kind = p["kind"]
        extra = ""
        if kind == "review":
            st = {"APPROVED": "approved", "CHANGES_REQUESTED": "requested changes", "COMMENTED": "commented",
                  "DISMISSED": "dismissed"}.get(p.get("state"), (p.get("state") or "").lower())
            kind = f"review ({st})"
        if kind == "review comment":
            loc = f'<span class="mono">{esc(p.get("path"))}</span>'
            if p.get("subject_type") == "file":
                loc += " (whole file)"
            elif p.get("line"):
                ln = f"lines {p['start_line']}–{p['line']}" if p.get("start_line") and p["start_line"] != p["line"] else f"line {p['line']}"
                loc += f", {ln}" + (" (outdated)" if p.get("outdated") else "")
            if p.get("commit"):
                loc += f" at {esc(p['commit'])}"
            kind = f"review comment on {loc}"
            if p.get("reply_to"):
                kind += f", replying to {esc(p['reply_to'])}"
        elif kind == "discussion reply" and p.get("reply_to"):
            kind += f" to {esc(p['reply_to'])}"
        when = B.fmt_time(p["created"])
        edited = ""
        if p.get("updated") and (B.ts(p["updated"]) - B.ts(p["created"])).total_seconds() > 90:
            edited = f" · edited until {B.fmt_time(p['updated'])}"
        link = f' · <a href="{esc(p["url"])}">{esc(short_url(p["url"]).replace("github.com/vertical-cloud-lab/powder-doser/", ""))}</a>' if p.get("url") else ""
        tags = ""
        if sess:
            labs = ", ".join(f'<a href="#{s["label"]}">{s["label"]}</a>' for s in sess)
            tags += f' <span class="tag trig">STARTED SESSION{"S" if len(sess) > 1 else ""} {labs}</span>'
        elif not agent and B.AT_CLAUDE.search(p["body"]):
            tags += ' <span class="tag addr">ADDRESSED @claude · no log archived</span>'
            counts["@claude posts without an archived log"] += 1
        if not agent and re.search(r"@copilot\b", p["body"], re.I):
            tags += ' <span class="tag addr">ADDRESSED @copilot</span>'
            counts["posts addressing @copilot"] += 1
        if p["id"] in tracking_of:
            tags += f' <span class="tag agent">POSTED BY SESSION <a style="color:#fff" href="#{tracking_of[p["id"]]["label"]}">{tracking_of[p["id"]]["label"]}</a></span>'
        if p.get("minimized"):
            tags += ' <span class="tag addr">HIDDEN ON GITHUB</span>'
        hdr = f'<div class="hdr">{who} · {kind} · {when}{edited}{link}{tags}</div>'
        ctx = ""
        if p["kind"] == "review comment" and p.get("diff_hunk"):
            lines = p["diff_hunk"].split("\n")
            tail = lines[-4:] if len(lines) > 4 else lines
            ctx = (f'<div class="ctx">Diff context (last {len(tail)} of {len(lines)} lines of the hunk):'
                   f'<pre>{esc(chr(10).join(tail))}</pre></div>')
        body = rend.post_html(p["body"]) if p["body"].strip() else '<p class="snote">(no text)</p>'
        counts["posts"] += 1
        counts["posts: " + p["kind"]] += 1
        counts["posts by agents" if agent else "posts by people"] += 1
        if not agent:
            persons[login] += 1
        out = [f'<div class="{cls}" id="{p["id"]}">{hdr}{ctx}<div class="body">{body}</div></div>']
        for s in sess:
            out.append(session_html(s, p))
        return "\n".join(out)

    # ---- body ------------------------------------------------------------------------------
    parts = []
    toc_rows = []
    words_by_thread = {}
    for t in order:
        n = t["number"]
        anchor = f"t{n}"
        meta = [f'{t["kind"]} opened by {esc(t["author"])} on {B.fmt_time(t["created"])}']
        if t.get("merged"):
            meta.append(f"merged {B.fmt_time(t['merged'])}")
        elif t.get("closed"):
            meta.append(f"closed {B.fmt_time(t['closed'])}")
        else:
            meta.append("open")
        if t.get("head"):
            meta.append(f'branch <span class="mono">{esc(t["head"])}</span> → <span class="mono">{esc(t["base"])}</span>')
        if t.get("category"):
            meta.append(f"category {esc(t['category'])}")
        if t.get("labels"):
            meta.append("labels: " + esc(", ".join(t["labels"])))
        n_sess = sum(len(by_trigger.get(p["id"], [])) for p in t["posts"]) + len(loose.get(n, []))
        meta.append(f'{len(t["posts"])} posts · {n_sess} sessions')
        meta.append(f'<a href="{esc(t["url"])}">{esc(short_url(t["url"]))}</a>')
        kind_short = {"Issue": "Issue", "Pull request": "PR", "Discussion": "Discussion"}[t["kind"]]
        parts.append(f'<h2 class="thread" id="{anchor}"><span class="tn">#{n}</span> · {esc(t["kind"])} · {esc(t["title"])}</h2>')
        parts.append(f'<div class="tmeta">{" · ".join(meta)}</div>')
        # posts in order, with sessions whose trigger was deleted placed at their start time
        lz = sorted(loose.get(n, []), key=lambda s: s["created"])
        for p in t["posts"]:
            while lz and lz[0]["created"] < p["created"]:
                parts.append(session_html(lz.pop(0), None))
            parts.append(post_html(t, p))
        while lz:
            parts.append(session_html(lz.pop(0), None))
        toc_rows.append((n, kind_short, t["title"], t["created"][:10], len(t["posts"]), n_sess, anchor))
        counts["threads"] += 1
        counts["threads: " + t["kind"]] += 1

    if unplaced and not only:
        parts.append('<h1 class="part" id="appendix">Appendix: a session whose thread is unknown</h1>')
        parts.append('<p>The comment that started this session was deleted from GitHub and the session '
                     'posted nothing, so its thread is unknown. It is printed here so that all sessions '
                     'of the archive are in this document.</p>')
        for s in unplaced:
            parts.append(session_html(s, None))
            counts["sessions in the appendix"] += 1

    body_html = "\n".join(parts)
    # math
    rendered, kmod = katex_render(rend.math, work)
    body_html = fill_math(body_html, rendered, rend.math)
    n_math_fail = sum(1 for r in rendered if r is None)

    # ---- front matter ----------------------------------------------------------------------
    first = min(t["created"] for t in threads.values())
    n_sessions = len(sessions)
    info = {
        "threads": counts["threads"], "issues": counts["threads: Issue"],
        "pull_requests": counts["threads: Pull request"], "discussions": counts["threads: Discussion"],
        "posts": counts["posts"], "posts_by_people": counts["posts by people"],
        "posts_by_agents": counts["posts by agents"],
        "posts_by_kind": {k[7:]: v for k, v in counts.items() if k.startswith("posts: ")},
        "sessions": n_sessions, "sessions_placed": counts["sessions placed"],
        "sessions_under_trigger": sum(len(v) for v in by_trigger.values()),
        "sessions_trigger_deleted": sum(len(v) for v in loose.values()),
        "sessions_in_appendix": counts["sessions in the appendix"],
        "replies_printed": counts["replies printed"], "replies_printed_once": counts["replies printed once"],
        "at_claude_without_log": counts["@claude posts without an archived log"],
        "posts_addressing_copilot": counts["posts addressing @copilot"],
        "math": len(rend.math), "math_fallback": n_math_fail,
        "late_posts_kept": [{"thread": n, "post": pid, "created": c} for n, pid, c in late_posts],
        "session_prompts": dict(sstats),
        "omissions": dict(omit_stats),
        "sanitizer": dict(rend.stats),
    }
    persons_other = {k: v for k, v in sorted(persons.items(), key=lambda x: -x[1]) if k not in AUTHOR_LOGINS}
    info["people_other_than_authors"] = {k: {"name": person(k, users), "posts": v} for k, v in persons_other.items()}
    info["people_authors"] = {k: v for k, v in persons.items() if k in AUTHOR_LOGINS}

    bo = config.get("build_options") or {}
    options = []
    if bo.get("left_out_threads"):
        options.append(f"This build leaves out threads {', '.join('#%d' % n for n in bo['left_out_threads'])} "
                       f"({bo.get('left_out_posts', 0):,} posts and {bo.get('left_out_sessions', 0)} sessions).")
    if bo.get("authors_only"):
        options.append("In this build, posts by people other than the four authors are left out; each is "
                       "replaced by a one-line note with its link.")
    options_html = "".join(f'<div class="t4">{esc(o)}</div>' for o in options)
    coverage_lead = "".join(esc(o) + " " for o in options)
    coverage_except = " except the threads named above" if bo.get("left_out_threads") else ""
    contrib = {k: v for k, v in omit_stats.items() if k.startswith("#") and k.endswith(B.CONTRIB_NOTE)}
    n_contrib_posts, n_contrib_passages = len(contrib), sum(contrib.values())
    n_contrib_replies = counts["replies left out (contributions)"] + sum(
        1 for s in sessions for it in s["items"] if it.get("omitted") == "part")
    info["build_options"] = bo
    info["left_out_contributions"] = {"posts": n_contrib_posts, "passages_in_posts": n_contrib_passages,
                                      "replies_whole": counts["replies left out (contributions)"],
                                      "replies_in_part": n_contrib_replies - counts["replies left out (contributions)"]}
    max_label = max((int(s["label"][1:]) for s in sessions), default=0)
    left_out = sstats
    n_skill = left_out.get("left out: skill instructions", 0)
    n_img = left_out.get("left out: image-size notes", 0)
    n_ctx = left_out.get("noted: context summary", 0)
    last = max(p["created"] for t in threads.values() for p in t["posts"] if p["created"] < B.CUTOFF)
    title_page = f"""
<div class="title-page">
<div class="t1">{esc(B.DOC_TITLE)}</div>
<div class="t2">Supplementary Information for <i>{esc(B.PAPER_TITLE)}</i></div>
<div class="t3">{esc(B.AUTHORS)}</div>
<div class="t4">This part of the Supplementary Information prints the design discussion held on GitHub, in the
issues, pull requests and discussions of the project's repository
(<a href="{B.GH}">github.com/vertical-cloud-lab/powder-doser</a>), from {long_date(first)} to 28 December 2026:
every post, by people and by AI agents, in full and in order. Under the comment that started each one, it
prints the {n_sessions} Claude Code sessions whose logs are archived on Zenodo
(<a href="{B.ZENODO_LOGS}">doi.org/10.5281/zenodo.25776443</a>), with every reply of the agent. The
complete logs, with the agents' tool calls, tool output and thinking, are in that archive.</div>
<table class="counts">
<tr><td>Threads</td><td>{info['threads']} ({info['issues']} issues, {info['pull_requests']} pull requests, {info['discussions']} discussions)</td></tr>
<tr><td>Posts</td><td>{info['posts']:,} ({info['posts_by_people']:,} by people, {info['posts_by_agents']:,} by AI agents and bots)</td></tr>
<tr><td>Claude Code sessions</td><td>{n_sessions} ({info['replies_printed'] + info['replies_printed_once']:,} replies, printed in full)</td></tr>
<tr><td>Period</td><td>{long_date(first)} to 28 December 2026 (UTC)</td></tr>
</table>
<div class="t4"><b>{esc(B.LICENSE_NOTE)}</b></div>
{options_html}
<div class="t4" style="margin-top:18pt; font-size:8pt; color:#444">Compiled on {dt.date.today().isoformat()} by
<span class="mono">paper/si_part2/build_si_part2.py</span> from the GitHub API and the session-log archive.
Times are UTC. Contents on page 3; a guide to reading this document is on page 2.</div>
</div>
"""
    guide = f"""
<div class="guide break" id="guide">
<h1>How to read this document</h1>
<h4>What is in it, and in what order</h4>
<p>Each thread (issue, pull request or discussion) starts with a shaded heading: its number, kind and title,
then who opened it and when, whether it was merged or closed, its branch, and its number of posts and
sessions. Threads are in the order they were opened, oldest first, and the posts of each thread are in
the order they were made: the opening post, comments, reviews and review comments (with the file, line and
commit they refer to, and the last lines of the diff they comment on). Times are UTC. Posts by people
and by bots are printed in full; nothing has been shortened. The contents (page 3) list every thread with
its page, and the PDF's bookmarks lead to every thread and session.</p>
<h4>Telling people from agents</h4>
<div class="legend">
<div class="post human"><div class="hdr"><span class="who">login</span> (Name) <span class="tag human">PERSON</span> · comment · time · link</div><div class="body">A post by a person: solid blue bar.</div></div>
<div class="post agent"><div class="hdr"><span class="who">claude[bot]</span> <span class="tag agent">AGENT</span> Claude Code · comment · time</div><div class="body">A post by an AI agent or bot: grey background and grey bar. <span class="tag agent">POSTED BY SESSION S12</span> marks the progress comment that a session wrote and updated; the version printed is the last.</div></div>
<div class="post human trigger"><div class="hdr"><span class="who">login</span> <span class="tag human">PERSON</span> · comment · time <span class="tag trig">STARTED SESSION S12</span></div><div class="body">A post that started a Claude Code session: orange bar. The session follows it in an orange box.</div></div>
</div>
<p><span class="tag addr">ADDRESSED @claude · no log archived</span> marks a post that called Claude Code
whose session log is not in the archive: GitHub keeps run logs for 90 days, so sessions before the
archive began (most of July 2026), and runs of other workflows (such as the print workflow), have none;
the agent's reply is still in the thread. <span class="tag addr">ADDRESSED @copilot</span> marks a post that
called the GitHub Copilot coding agent, whose sessions were not archived; its replies and commits are in the
pull requests it opened.</p>
<h4>Sessions</h4>
<p>Each box gives the session's number (S1 to S{max_label}, in order of starting), the model it started
with (and any other model that replied), when the run started, its run link, its number of tool calls and
replies, and then every reply of the agent in order, each with the number of tool calls made before it.
The prompt of each session is the post above the box (the workflow sends the agent that post, its thread and
standing instructions). Left out, as the request for this document asked: the workflow's standing
instructions and the skill instructions loaded into a session ({n_skill} times), the harness's notes on
images ({n_img}), and the context summaries the harness wrote when a session ran out of context ({n_ctx};
a one-line note marks each). Also left out, because they run to millions of words: the tool calls, their
output, and the thinking text. All of these are in the archive on Zenodo
(<a href="{B.ZENODO_LOGS}">10.5281/zenodo.25776443</a>), one file per session, named in each box. A reply
that only repeats a post of the thread (usually the agent's final progress comment) is printed once, in
the post, and a one-line note stands in its place.</p>
<h4>Images, links and redactions</h4>
<p>Images are replaced by their caption (alt text) and a link to the image. Links are kept and can be
clicked. As in the session-log archive, credentials, e-mail addresses, IP addresses, phone numbers, share
links, and the names of private devices and networks are replaced by <span class="mono">[REDACTED …]</span>;
the same rules were applied to the GitHub text (a share link goes whole, with its link target), and the
archive's own redactions are kept. Three passages that looked up details of individuals (a LinkedIn search
for a person, in pull request #97, and a search for a maintainer's personal profiles, in pull request #43)
are left out and marked. So are judgments of whether a named person earned authorship, and the agents'
reviews of people's contributions made for that purpose ({n_contrib_passages} passages in {n_contrib_posts}
posts, and {n_contrib_replies} session replies, whole or in part), each marked <i>[{esc(B.CONTRIB_NOTE)}]</i>; the technical parts of
the same posts are printed. Names and GitHub user names are kept.</p>
<h4>Posts by other people</h4>
<p>{esc(B.LICENSE_NOTE)} The authors' own posts, and the agents' posts and replies, are part of this
Supplementary Information.</p>
<h4>Coverage</h4>
<p>{coverage_lead}Every issue, pull request and discussion opened through 28 December 2026 is here{coverage_except}, with every post made
through that day ({last[:10]} is the last). The one archived session started after that day (S{n_sessions},
29 December) is printed with the comment that started it and the comment it posted. Sessions whose
starting comment was later deleted are printed in their thread at the time they started, with a note.</p>
</div>
"""
    toc = ['<div class="break" id="contents"><h1 style="font-size:14pt;margin:0 0 4pt 0">Contents</h1>',
           '<table class="toc"><thead><tr><th>#</th><th>Kind</th><th>Title</th><th class="d">Opened</th>'
           '<th class="num">Posts</th><th class="num">Sessions</th><th class="pg">Page</th></tr></thead><tbody>']
    for n, kind, title, opened, np_, ns, anchor in toc_rows:
        toc.append(f'<tr><td class="n"><a href="#{anchor}">#{n}</a></td><td>{kind}</td>'
                   f'<td><a href="#{anchor}">{esc(title)}</a></td><td class="d">{opened}</td><td class="num">{np_}</td>'
                   f'<td class="num">{ns}</td><td class="pg"><a href="#{anchor}">{{PG:{anchor}}}</a></td></tr>')
    if unplaced and not only:
        toc.append('<tr><td></td><td></td><td><a href="#appendix">Appendix: a session whose thread is unknown</a></td>'
                   '<td></td><td></td><td class="num">1</td><td class="pg"><a href="#appendix">{PG:appendix}</a></td></tr>')
    toc.append("</tbody></table></div>")
    toc_html = "\n".join(toc)

    kcss = ""
    if kmod:
        kcss = (kmod / "dist" / "katex.min.css").read_text(encoding="utf-8")
        fonts = (kmod / "dist" / "fonts").resolve()
        kcss = kcss.replace("url(fonts/", f"url(file://{fonts}/")
    doc = ("<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">"
           f"<title>{esc(B.DOC_TITLE)}</title><style>{kcss}</style><style>{CSS}</style></head><body>"
           f"{title_page}{guide}{toc_html}"
           f'<h1 class="part" id="threads">Threads</h1>{body_html}</body></html>')

    # ---- print ------------------------------------------------------------------------------
    work.mkdir(parents=True, exist_ok=True)
    (work / "report_partial.json").write_text(json.dumps(info, indent=1, ensure_ascii=False))
    anchors = [r[6] for r in toc_rows] + (["appendix"] if unplaced and not only else [])
    pass1 = doc.replace("{PG:", "{PG:")
    pass1 = re.sub(r"\{PG:([^}]+)\}", "0000", doc)
    (work / "pass1.html").write_text(pass1, encoding="utf-8")
    if html_only:
        return info
    pdf1 = work / "pass1.pdf"
    print_pdf(work / "pass1.html", pdf1)
    pages = dest_pages(pdf1)
    missing = [a for a in anchors if a not in pages]
    if missing:
        B.die(f"no destination in the PDF for {missing[:5]}")
    final = re.sub(r"\{PG:([^}]+)\}", lambda m: str(pages[m.group(1)]), doc)
    (work / "final.html").write_text(final, encoding="utf-8")
    pdf2 = work / "pass2.pdf"
    info["layout"] = print_pdf(work / "final.html", pdf2)
    info["print_scale"] = SCALE
    pages2 = dest_pages(pdf2)
    bad = [a for a in anchors if pages2.get(a) != pages.get(a)]
    if bad:
        B.die(f"page numbers moved between passes for {bad[:5]}")
    # merge Chrome's one-operator-per-glyph text into TJ arrays, then check that nothing moved
    import compact_text
    pdf3 = work / "compact.pdf"
    compact_text.main(str(pdf2), str(pdf3))
    info["compaction"] = verify_same(pdf2, pdf3, work)
    # bookmarks
    add_outline(pdf3, out_pdf, order, sessions, by_trigger, loose, unplaced, pages2, only)
    info.update(check_pdf(out_pdf, work, info, config.get("gitleaks_allow", [])))
    # no private value may survive in the PDF's text (values are counted, never printed)
    text = (work / "si_part2.txt").read_text(encoding="utf-8", errors="replace")
    text += "\n" + (work / "si_part2_links.txt").read_text(encoding="utf-8", errors="replace")
    flat = re.sub(r"\s+", "", text)
    leaks = Counter()
    for v, cat in {**R.values, **R_sessions.values}.items():
        if len(v) >= 6 and (v in text or re.sub(r"\s+", "", v) in flat):
            leaks[cat] += 1
    info["private_values_checked"] = len({**R.values, **R_sessions.values})
    info["private_values_found_in_pdf"] = dict(leaks)
    if leaks and not only:
        B.die(f"private values left in the PDF text: {dict(leaks)}")
    # pieces of share links, Net ID paths, printer serials and tailnet logins (redact.leftovers)
    ptxt = (work / "si_part2.txt").read_text(encoding="utf-8", errors="replace")
    left = redact.leftovers(ptxt) + redact.leftovers(re.sub(r"(?<=\S)\n(?=\S)", "", ptxt), redact.SHARE_KINDS)
    left_links = redact.leftovers((work / "si_part2_links.txt").read_text(encoding="utf-8", errors="replace"))
    info["leftovers_in_text"] = dict(left)
    info["leftovers_in_link_targets"] = dict(left_links)
    if (left or left_links) and not only:
        B.die(f"leftover pieces in the PDF (kind: count): text {dict(left)}, link targets {dict(left_links)}")
    if info["gitleaks"] and not only:
        B.die(f"gitleaks findings in the PDF text or links (rule, file, line): {info['gitleaks'][:5]}")
    if (info["type3_fonts"] or info["fonts_not_embedded"]) and not only:
        B.die(f"Type 3 or unembedded fonts: {info['type3_fonts']} {info['fonts_not_embedded']}")
    report = out_pdf.with_name(out_pdf.stem + "_report.json")
    rep = dict(info)
    rep["redactions_github_by_type"] = dict(R.by_category)
    rep["redactions_sessions_by_type"] = dict(R_sessions.by_category)
    loc = defaultdict(Counter)
    for (cat, where), n in R.counts.items():
        loc[cat][re.sub(r" \(.*\)$", "", where)] += n
    rep["redactions_github_by_location"] = {k: dict(v) for k, v in loc.items()}
    sloc = defaultdict(Counter)
    for (cat, where), n in R_sessions.counts.items():
        sloc[cat][where] += n
    rep["redactions_sessions_by_location"] = {k: dict(v) for k, v in sloc.items()}
    if not only:
        report.write_text(json.dumps(rep, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return info


# Print scale: the stylesheet's 8.6 pt body prints at 7.5 pt (code at 6.4 pt), which keeps the
# document near 1,500 pages. The layout is measured at the same scale (viewport 696 px / SCALE).
SCALE = 0.87


def print_pdf(html_path, pdf_path):
    from playwright.sync_api import sync_playwright
    footer = ('<div style="font-family:\'Noto Sans\',sans-serif;font-size:6.8pt;color:#555;width:100%;'
              'padding:0 13mm;display:flex;justify-content:space-between;">'
              f'<span>{FOOTER_TITLE}</span><span>page <span class="pageNumber"></span> of '
              '<span class="totalPages"></span></span></div>')
    with sync_playwright() as p:
        exe = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium")
        browser = p.chromium.launch(executable_path=exe, args=["--disable-gpu", "--font-render-hinting=none"])
        page = browser.new_page(viewport={"width": round(696 / SCALE), "height": 1000})
        page.set_default_timeout(0)
        page.emulate_media(media="print")
        page.goto(html_path.resolve().as_uri(), wait_until="load", timeout=0)
        page.evaluate("document.fonts.ready.then(() => true)")
        # shrink tables that are wider than the text block, down to 55 %; then let words in cells break
        lay = page.evaluate("""() => {
          const W = document.body.clientWidth;
          let n = 0;
          for (const t of document.querySelectorAll('table')) {
            if (t.classList.contains('toc') || t.classList.contains('counts')) continue;
            let f = 100;
            while (t.scrollWidth > (t.parentElement.clientWidth || W) + 1 && f > 55) {
              f -= 5; t.style.fontSize = (0.92 * f / 100) + 'em'; n++;
            }
            if (t.scrollWidth > (t.parentElement.clientWidth || W) + 1) {
              for (const c of t.querySelectorAll('td,th')) c.style.overflowWrap = 'anywhere';
            }
            if (t.scrollWidth > (t.parentElement.clientWidth || W) + 1) {
              t.style.tableLayout = 'fixed'; t.style.width = '100%';
              for (const c of t.querySelectorAll('td,th')) c.style.wordBreak = 'break-all';
            }
          }
          for (const k of document.querySelectorAll('.katex-display')) {
            const w = k.scrollWidth, cw = k.clientWidth;
            if (w > cw + 1) { const s = cw / w; k.firstElementChild.style.fontSize = (s * 100) + '%'; }
          }
          // anything wider than the page makes Chrome shrink the whole document to fit: find it
          const vw = document.documentElement.clientWidth, over = [];
          if (document.documentElement.scrollWidth > vw + 1) {
            for (const el of document.body.querySelectorAll('*')) {
              if (el.children.length) continue;
              const r = el.getBoundingClientRect();
              if (r.right > vw + 1) { over.push(el.tagName + ': ' + (el.textContent || '').slice(0, 80)); if (over.length >= 8) break; }
            }
          }
          return {shrunk: n, overflow: document.documentElement.scrollWidth - vw, over: over};
        }""")
        if lay["overflow"] > 1:
            browser.close()
            B.die(f"content wider than the page by {lay['overflow']} px (Chrome would shrink every page): "
                  f"{lay['over']}")
        page.pdf(path=str(pdf_path), format="A4", print_background=True, display_header_footer=True,
                 header_template="<span></span>", footer_template=footer, scale=SCALE,
                 margin={"top": "13mm", "bottom": "14mm", "left": "13mm", "right": "13mm"},
                 prefer_css_page_size=False)
        browser.close()
    return lay


def verify_same(a, b, work, dpi=40):
    """Every page of b renders like the same page of a, and the text extracts the same."""
    from PIL import Image, ImageChops
    ta, tb = (subprocess.run(["pdftotext", "-enc", "UTF-8", str(x), "-"], capture_output=True,
                             text=True).stdout.split("\f") for x in (a, b))
    if len(ta) != len(tb):
        B.die("page count differs after compaction")
    # pdftotext can group lines differently when glyph runs are merged (an extra empty line on
    # one page of the full build); the words must be the same on every page
    norm = lambda s: re.sub(r"\s+", " ", s).strip()
    ws_only = [i + 1 for i, (x, y) in enumerate(zip(ta, tb)) if x != y]
    bad = [i for i in ws_only if norm(ta[i - 1]) != norm(tb[i - 1])]
    if bad:
        B.die(f"text differs after compaction on pages {bad[:10]}")
    d = work / "cmp"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir()
    subprocess.run(["pdftoppm", "-r", str(dpi), "-gray", str(a), str(d / "a")], check=True)
    subprocess.run(["pdftoppm", "-r", str(dpi), "-gray", str(b), str(d / "b")], check=True)
    worst = 0.0
    pages = sorted(d.glob("a-*.pgm"))
    for pa in pages:
        pb = d / pa.name.replace("a-", "b-", 1)
        ia, ib = Image.open(pa), Image.open(pb)
        if ia.size != ib.size:
            B.die(f"page size differs after compaction: {pa.name}")
        h = ImageChops.difference(ia, ib).histogram()
        worst = max(worst, sum(i * c for i, c in enumerate(h)) / (ia.size[0] * ia.size[1]))
    shutil.rmtree(d, ignore_errors=True)
    if worst > 0.05:
        B.die(f"compaction changed a page (worst mean pixel difference {worst:.3f})")
    return {"pages_compared": len(pages), "worst_mean_pixel_difference": round(worst, 4),
            "pages_whose_text_differs_only_in_whitespace": ws_only,
            "bytes_before": a.stat().st_size, "bytes_after": b.stat().st_size}


def dest_pages(pdf):
    """Named destination -> 1-based page number."""
    import pikepdf
    out = {}
    with pikepdf.open(pdf) as doc:
        pages = {p.objgen: i + 1 for i, p in enumerate(doc.pages)}
        root = doc.Root

        def take(name, dest):
            if isinstance(dest, pikepdf.Dictionary) and "/D" in dest:
                dest = dest.D
            try:
                out[str(name)] = pages[dest[0].objgen]
            except Exception:
                pass
        if "/Dests" in root:
            for k, v in root.Dests.items():
                take(k.lstrip("/"), v)
        if "/Names" in root and "/Dests" in root.Names:
            from pikepdf import NameTree
            for k, v in NameTree(root.Names.Dests).items():
                take(k, v)
    return out


def add_outline(src, dst, order, sessions, by_trigger, loose, unplaced, pages, only):
    import pikepdf
    from pikepdf import OutlineItem
    with pikepdf.open(src) as doc:
        n = len(doc.pages)
        with doc.open_outline() as ol:
            ol.root.clear()
            ol.root.append(OutlineItem("Title page", 0))
            if "guide" in pages:
                ol.root.append(OutlineItem("How to read this document", pages["guide"] - 1))
            if "contents" in pages:
                ol.root.append(OutlineItem("Contents", pages["contents"] - 1))
            th = OutlineItem("Threads", pages.get("t%d" % order[0]["number"], 1) - 1) if order else None
            if th:
                ol.root.append(th)
            for t in order:
                a = f"t{t['number']}"
                title = f"#{t['number']} {t['kind']}: {t['title']}"
                it = OutlineItem(title[:160], pages.get(a, 1) - 1)
                ids = [s for p in t["posts"] for s in by_trigger.get(p["id"], [])] + loose.get(t["number"], [])
                for s in sorted(ids, key=lambda s: s["created"]):
                    if s["label"] in pages:
                        it.children.append(OutlineItem(f"Session {s['label']}, {s['created'][:10]}", pages[s["label"]] - 1))
                th.children.append(it)
            if unplaced and not only and "appendix" in pages:
                ap = OutlineItem("Appendix: a session whose thread is unknown", pages["appendix"] - 1)
                for s in unplaced:
                    if s["label"] in pages:
                        ap.children.append(OutlineItem(f"Session {s['label']}", pages[s["label"]] - 1))
                ol.root.append(ap)
        doc.docinfo["/Title"] = B.DOC_TITLE
        doc.docinfo["/Author"] = B.AUTHORS
        doc.docinfo["/Subject"] = "Supplementary Information, Part 2, for: " + B.PAPER_TITLE
        doc.docinfo["/Creator"] = "paper/si_part2/build_si_part2.py (headless Chrome)"
        doc.save(dst, linearize=False, object_stream_mode=pikepdf.ObjectStreamMode.generate,
                 compress_streams=True)


def check_pdf(pdf, work, info, allow=()):
    out = {}
    r = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True)
    m = re.search(r"Pages:\s+(\d+)", r.stdout)
    out["pages"] = int(m.group(1)) if m else None
    out["bytes"] = pdf.stat().st_size
    txt = work / "si_part2.txt"
    subprocess.run(["pdftotext", "-enc", "UTF-8", str(pdf), str(txt)], check=True)
    text = txt.read_text(encoding="utf-8", errors="replace")
    out["words"] = len(text.split())
    fonts = subprocess.run(["pdffonts", str(pdf)], capture_output=True, text=True).stdout
    out["type3_fonts"] = sorted({l.split()[0] for l in fonts.splitlines()[2:] if " Type 3 " in l})
    out["fonts_not_embedded"] = sorted({l.split()[0] for l in fonts.splitlines()[2:]
                                        if len(l.split()) > 4 and l.split()[-5] == "no"})
    out["redaction_markers_in_text"] = len(re.findall(r"\[REDACTED", text))
    # link targets: they are not in the text layer, so check them separately
    import pikepdf
    from urllib.parse import unquote
    uris = []
    with pikepdf.open(pdf) as doc:
        for pg in doc.pages:
            for an in pg.get("/Annots", []):
                act = an.get("/A")
                if act is not None and "/URI" in act:
                    uris.append(str(act.URI))
    (work / "si_part2_links.txt").write_text("\n".join(uris + [unquote(u) for u in uris]), encoding="utf-8")
    out["links"] = len(uris)
    probe = redact.Redactor(env={})
    probe_text = "\n".join(unquote(u) for u in uris)
    probe.redact(probe_text, "links")
    out["pattern_hits_in_links"] = dict(probe.by_category)
    # gitleaks dir takes one path (given two, it scans the current directory): scan a folder
    # that holds only the text and the link targets
    gl = work / "gitleaks.json"
    scan = work / "gitleaks_scan"
    shutil.rmtree(scan, ignore_errors=True)
    scan.mkdir()
    shutil.copy(txt, scan / "si_part2.txt")
    shutil.copy(work / "si_part2_links.txt", scan / "si_part2_links.txt")
    gl.unlink(missing_ok=True)
    r = subprocess.run(["gitleaks", "dir", "--no-banner", "--redact", "--report-format", "json",
                        "--report-path", str(gl), str(scan)], capture_output=True, text=True)
    if r.returncode not in (0, 1) or not gl.exists():
        B.die(f"gitleaks failed: {r.stderr[-300:]}")
    findings = json.loads(gl.read_text())
    # a finding is allowed when its line holds a public string listed in config.json
    # (gitleaks_allow), such as a distributor's part number
    lines = {n: (scan / n).read_text(encoding="utf-8", errors="replace").split("\n")
             for n in ("si_part2.txt", "si_part2_links.txt")}
    out["gitleaks"], out["gitleaks_allowed"] = [], []
    for f in findings:
        name = Path(f["File"]).name
        line = lines[name][f["StartLine"] - 1] if 0 < f["StartLine"] <= len(lines[name]) else ""
        ok = any(a["rule"] == f["RuleID"] and a["text"] in line for a in allow)
        (out["gitleaks_allowed"] if ok else out["gitleaks"]).append(
            {"rule": f["RuleID"], "file": name, "line": f["StartLine"]})
    shutil.rmtree(scan, ignore_errors=True)
    out["question_marks_pairs"] = text.count("??")
    return out
