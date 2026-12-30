# SI Part 2: design discussion and AI sessions

[`../si_part2.pdf`](../si_part2.pdf) is "Supplementary Information, Part 2: design discussion and
AI sessions", the second file of the paper's SI (Sterling, 30 Dec 2026, PR #242). It prints:

- every issue, pull request and discussion of this repository opened through 28 December 2026,
  oldest first, with every post in full: opening posts, comments, reviews, and review comments
  with the file, line and commit they refer to, by people and by bots;
- under the comment that started each one, the 496 Claude Code sessions of the session-log ZIP
  ([10.5281/zenodo.25776443](https://doi.org/10.5281/zenodo.25776443)): model, start time, run
  link, number of tool calls, and every reply of the agent.

Left out, and said so in the PDF's guide: the tool calls, their output and the thinking text
(they are in the ZIP); workflow and skill instructions, and the harness's notes on images and
context summaries; images (each is replaced by its caption and link); passages that looked up a
private individual's details; and judgments of whether a named person earned authorship, with
the agents' reviews of people's contributions made for that purpose, each marked
`[Left out: discussion of a person's contributions]` while the technical parts of the same posts
are printed (Sterling, 30 Dec 2026, PR #242). The PDF is journal-neutral, so the journal upload
and the ChemRxiv preprint use the same file.

The title page and the reading guide say: "Posts by people other than the authors are reproduced
from the public repository. They remain their authors' own and are not covered by this article's
license." The repository's README says the same under "Licenses".

[`../si_part2_report.json`](../si_part2_report.json) is the build's record: counts of threads,
posts, sessions and replies, redactions by type and location (never a value), omissions, the
people whose posts appear, pages, size, words and the checks below.

## Rebuilding

```bash
# 1. the threads (unredacted, so the cache stays outside the repository)
python3 paper/si_part2/fetch_threads.py --cache /tmp/si_part2_cache
# 2. the session logs, from Zenodo, unpacked into their own directory
curl -L -o /tmp/logs.zip "https://zenodo.org/api/records/25776443/files/powder-doser-ai-session-logs.zip/content"
mkdir -p /tmp/logs && unzip -q /tmp/logs.zip -d /tmp/logs
python3 paper/si_part2/fetch_threads.py --cache /tmp/si_part2_cache --runs /tmp/logs/index.csv
# 3. the PDF
KATEX_DIR=/path/to/node_modules/katex python3 paper/si_part2/build_si_part2.py \
    --cache /tmp/si_part2_cache --zip /tmp/logs
```

Needs: `pip install cmarkgfm markdown-it-py mdit-py-plugins linkify-it-py emoji beautifulsoup4
lxml playwright pikepdf pymupdf fonttools`; Google Chrome; `npm install katex`; poppler-utils
(pdftotext, pdftoppm, pdfinfo, pdffonts); gitleaks; fonts Noto Sans, Noto Sans Mono, Noto Sans
Symbols, Noto Sans Symbols2 and Noto Sans Math (Ubuntu: fonts-noto-core, fonts-noto-mono), DejaVu
Sans and Sans Mono, Droid Sans Fallback (fonts-droid-fallback, for the few CJK characters), and a
*static* instance of the monochrome Noto Emoji
(`fonttools varLib.instancer "NotoEmoji[wght].ttf" wght=400 -o NotoEmoji-Regular.ttf`, into
`~/.fonts`). Do not install Noto Color Emoji, and do not use the variable Noto Emoji: Chrome
prints both as Type 3 fonts. Chrome also prints Noto Sans CJK (an OpenType collection) as Type 3,
so the stylesheet puts DejaVu and Droid Sans Fallback ahead of it; the build stops on a Type 3
font. The fetch reads `GITHUB_READ_TOKEN`, `DEFAULT_WORKFLOW_TOKEN` or
`GH_TOKEN` (read access); private values for redaction come from the environment
(`redact.PRIVATE_ENV`) and from an optional `--private-terms FILE` that is never committed.

Two options that are not used for `paper/si_part2.pdf` (the build refuses to write it with them;
give `--out`): `--leave-out-threads 26,27,40-43` leaves out whole threads, with the sessions placed
in them, and `--authors-only` prints only the four authors' posts among people's posts, each other
person's post becoming a one-line note with its link. The title page and the guide say what a
build left out.

To append Part 2 to the SI as one file later: `qpdf --empty --pages paper/si.pdf
paper/si_part2.pdf -- si_with_part2.pdf` (the bookmarks of Part 2 are then lost; pikepdf can
copy them).

## Files

| File | What it does |
|---|---|
| [`fetch_threads.py`](fetch_threads.py) | GitHub REST and GraphQL: issues, pull requests, comments, reviews, review comments, discussions, user names; `--runs`: the Actions run of each session |
| [`build_si_part2.py`](build_si_part2.py) | Matches each session to the comment that started it, redacts, and calls the layout |
| [`si2_html.py`](si2_html.py) | Markdown to HTML (cmark-gfm for posts, markdown-it-py for replies), KaTeX, the layout, printing with Chrome (two passes for the contents' page numbers), bookmarks, checks |
| [`compact_text.py`](compact_text.py) | Merges Chrome's one-operator-per-glyph text into TJ arrays (about 30% smaller); the build checks that every page renders and extracts as before |
| [`redact.py`](redact.py) | The redaction rules, and the check for leftover pieces; tests in [`../../scripts/tests/test_si_part2_redact.py`](../../scripts/tests/test_si_part2_redact.py) |
| [`config.json`](config.json) | Public settings: sessions whose starting comment was deleted, passages left out (posts, and session replies), and values of the ZIP's redaction that are not private in the GitHub text |

## Redaction order

Share links (Google, OneDrive and SharePoint, Dropbox, Box, Zoom, Teams and the like) and signed
URLs are matched first, before any other rule, and each is replaced whole, so the link target goes
with the text. A value rule that ran first used to split a SharePoint recording link at the Net ID
inside its `id=` parameter and leave the rest of the URL, share token included, in two posts
(pull requests #97 and #184, found by Sterling in `2f145d5`). A URL may contain `%` codes and
earlier `[REDACTED …]` marks, and a share link may contain spaces (in a Markdown link destination,
or a file name pasted with its spaces); a share link written without `https://` is caught too, and
what is left of a URL right after a share-link or Net ID mark goes as well. Then come the private
values, credentials, e-mail addresses, tailnet names and logins (`name@` with no domain, as
`tailscale status` prints them), Bambu Lab printer serial numbers (15 capitals and digits, as in
`device/<serial>/report`), MAC, IP and phone numbers.

## Omissions (`config.json`, "omissions")

A post: `{"post": "c<comment id>"}` (or `i<n>`, `r<id>`, `v<id>`), with `"whole": true` or a
passage from its start line up to (not including) its end line; no end means to the end of the
post. Lines are named by `"start_sha"` and `"end_sha"`, the first 12 hex digits of the SHA-256 of
the stripped line (`build_si_part2.line_sha`), so that this public file does not repeat what the
PDF leaves out; `"start_text"`/`"end_text"` (literal text that begins a line) and `"start"`/`"end"`
(regular expressions) also work. A session reply:
`{"session": "<run id>", "reply": k}` (1-based, among the session's replies; a list for several),
with `"whole": true` or anchors, or `{"session": "<run id>", "replies": "all"}`. `"note"` gives the
text of the mark; without it the mark is `[Left out: discussion of a person's contributions]`.
The build stops if an anchor or a reply is not found.

## How each session finds its comment

The workflow posts a progress comment that links the run (`actions/runs/<id>`), so the run
identifies the thread. The Actions API gives the run's event, start time and the person who
started it. The comment that started it is that person's latest post in the thread that
mentions `@claude` and was made (or edited) up to 30 minutes (3 for edits) before the run
started; for an `issues` event it is the opening post, and for a `pull_request_review` event the
review. Of the 496 sessions, 492 match this way. Three started from comments that were later
deleted (in #116, #124 and #172); the progress comment or the agent's replies name the thread,
so they are printed in it at their start time, with a note (two are set in `config.json`). One
(S234, 25 Sep 2026, which stopped at once on a usage limit) left no trace on GitHub, so it is
printed in an appendix.

## Checks run by the build

- Every session of the ZIP is printed once; every thread, post and reply is counted in the report.
- The contents' page numbers are read from the first print's named destinations, and the second
  print must put every thread on the same page.
- No Type 3 font and no font that is not embedded (pdffonts).
- Nothing is wider than the page. Chrome shrinks every page of a document to fit its widest
  element, which once printed the text at 5.7 pt; the build now stops instead. The stylesheet's
  8.6 pt body text prints at 7.5 pt (`SCALE` in `si2_html.py`).
- No private value (from the environment, `--private-terms`, or recovered from the ZIP's
  redactions) in the PDF's text or in its link targets; gitleaks on both, which must find nothing
  but the public strings listed in `config.json` (`gitleaks_allow`: one DigiKey part number).
- No leftover pieces (`redact.leftovers`) in the PDF's text, in the same text with line breaks
  inside words removed (pdftotext breaks long URLs, even `share=`, across lines), or in the link
  targets as written and URL-decoded: a share-link URL, a `share=` or `e=` token, a Net ID path
  (`personal/<id>_<school>_edu`, also `%2F`/`%5F`-encoded), a SharePoint or OneDrive path next to
  a redaction mark, a printer serial number, a tailnet login. The check run on `2f145d5` finds the
  two share links and the printer serial that Sterling found by reading.
- The compacted PDF renders like Chrome's on every page (40 dpi, greyscale) and extracts the
  same words on every page (pdftotext may group one page's lines differently).

`reconcile.py` then counts threads, posts (by people and by agents), sessions, replies and
prompts in the API cache, the ZIP and the PDF's text, and explains each difference (the cutoff,
empty reviews, replies printed once):

    python3 paper/si_part2/reconcile.py --cache /tmp/si_part2_cache --zip <unpacked ZIP> \
        --report paper/si_part2_report.json --pdf paper/si_part2.pdf
