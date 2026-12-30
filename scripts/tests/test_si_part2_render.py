"""Tests for the Markdown handling of SI Part 2 (paper/si_part2/build_si_part2.py), on invented text."""
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "paper" / "si_part2"))

import build_si_part2 as B  # noqa: E402


@pytest.mark.parametrize("md", [
    "a\n```\ncode\n```\nb\n\nc",              # fences right after and before a line of text
    "x `y` z\n~~~\n```\n~~~\nend\n",          # a tilde fence holding a backtick line
    "```math\na^2\n```\nafter",
    "unclosed\n```\nstill code",
    "no fence at all",
    "",
])
def test_split_code_is_lossless(md):
    # a lost newline glues a fence to the line before it, and an unclosed fence swallows the post
    assert "".join(text for _, text in B.split_code(md)) == md


def test_split_code_marks_fences_and_inline_code():
    chunks = B.split_code("see `x`\n```py\ny = 1\n```\n")
    assert (True, "`x`") in chunks
    assert (True, "```py\ny = 1\n```\n") in chunks


def test_image_text():
    assert B.image_text("image", "https://example.org/a.png") == "[\\[image\\]](https://example.org/a.png)"
    assert B.image_text("Plot (v2)", "https://example.org/a b.png") == \
        "[\\[image: Plot (v2)\\]](<https://example.org/a b.png>)"
    assert B.image_text("", "") == "\\[image\\]"
    assert B.image_text("a <b>", "https://example.org/c.png", as_html=True) == \
        '<a href="https://example.org/c.png">[image: a &lt;b&gt;]</a>'


def test_sanitize_labels_alerts_and_suggestions():
    pytest.importorskip("bs4")
    pytest.importorskip("lxml")
    st = Counter()
    out = B.sanitize('<blockquote><p>[!WARNING]<br>\nBlocked</p></blockquote>'
                     '<pre lang="suggestion"><code>x = 1\n</code></pre>'
                     '<pre lang="suggestion"><code></code></pre>', st)
    assert '<strong class="alert">Warning</strong>' in out and "[!WARNING]" not in out
    assert "Suggested change (replaces the lines above):" in out
    assert "Suggested change: remove the lines above." in out
    assert st["review suggestions labelled"] == 2 and st["GitHub alerts labelled"] == 1


def test_post_with_fence_after_text_renders_code():
    pytest.importorskip("cmarkgfm")
    pytest.importorskip("bs4")
    pytest.importorskip("lxml")
    pytest.importorskip("markdown_it")
    pytest.importorskip("emoji")
    html = B.Renderer().post_html("Run:\n```bash\nls\n```\nDone.")
    assert '<pre><code class="language-bash">ls' in html
    assert "<p>Done.</p>" in html and "```" not in html


def test_omission_cuts_a_passage_by_literal_anchors():
    body = "Fix the bracket.\n\n### Authorship\nX did little.\n\n### Next steps\nPrint it."
    o = {"start_text": "### Authorship", "end_text": "### Next steps"}
    out = B.cut(body, o, "test")
    assert "X did little" not in out and "Fix the bracket." in out and "Print it." in out
    assert "[" + B.CONTRIB_NOTE + "]" in out
    assert B.cut(body, {"whole": True}, "test") == "*[" + B.CONTRIB_NOTE + "]*"
    with pytest.raises(SystemExit):
        B.cut(body, {"start_text": "### Authorship", "end_text": "### Missing"}, "test")
    # anchors by line hash, so that config.json does not repeat what is left out
    o = {"start_sha": B.line_sha("### Authorship"), "end_sha": B.line_sha("### Next steps")}
    assert B.cut(body, o, "test") == out


def test_session_omissions_whole_and_all():
    s = {"run_id": "123", "items": [{"type": "reply", "text": "a", "calls_before": 0},
                                     {"type": "note", "text": "n", "calls_before": 0},
                                     {"type": "reply", "text": "b", "calls_before": 2}]}
    stats = Counter()
    B.apply_session_omissions([s], [{"session": "123", "reply": 2, "whole": True}], stats)
    assert s["items"][2]["omitted"] == "whole" and s["items"][0].get("omitted") is None
    B.apply_session_omissions([s], [{"session": "123", "replies": "all"}], stats)
    assert all(it.get("omitted") == "whole" for it in s["items"] if it["type"] == "reply")
    with pytest.raises(SystemExit):
        B.apply_session_omissions([s], [{"session": "123", "reply": 9, "whole": True}], stats)


def test_parse_numbers():
    assert B.parse_numbers("26,27,40-43") == {26, 27, 40, 41, 42, 43}
    assert B.parse_numbers("") == set()
