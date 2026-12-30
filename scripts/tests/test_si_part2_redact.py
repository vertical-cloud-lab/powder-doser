"""Checks of SI Part 2's redaction rules (paper/si_part2/redact.py) on made-up text.

Every value below is invented. The rules are those of the session-log ZIP's README:
credentials, e-mail addresses, IP addresses, phone numbers, share links, and private device
and network names are replaced with [REDACTED ...]; ordinary text, versions, section numbers,
times, hashes and public links are kept.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "paper" / "si_part2"))

import redact  # noqa: E402


def red(text, values=()):
    return redact.Redactor(extra_values=values, env={}).redact(text, "test")


def test_contact_details_and_addresses():
    out = red("Mail jane.doe@example.edu or call (801) 555-0142; the Pi is at 192.168.4.27 "
              "and fd7a:115c:a1e0::1234:abcd, MAC 3a:9f:00:12:ab:cd.")
    assert "jane.doe" not in out and "555-0142" not in out and "192.168.4.27" not in out
    assert "fd7a:115c" not in out and "3a:9f:00" not in out
    assert out.count("[REDACTED") == 5


def test_keeps_ordinary_numbers_and_ssh_remotes():
    text = ("Version 02.04.00.70, section 2.2.1.3, at 20:40:41 UTC, commit 3d80d60, "
            "git@github.com:org/repo.git, $200 and $300, 127.0.0.1, 1.0.0, ratio 3:2:1.")
    assert red(text) == text


def test_share_links_and_signed_urls():
    out = red("See https://docs.google.com/presentation/d/abc/edit and "
              "https://byu-my.sharepoint.com/:p:/g/personal/x_byu_edu/Ab12 and "
              "https://example.com/file?X-Amz-Signature=abcdef123456 and "
              "https://github.com/o/r/pull/1?email_source=notifications&email_token=AB12CD34 and "
              "https://discord.gg/abcdef. Public: https://github.com/vertical-cloud-lab/powder-doser")
    assert out.count("[REDACTED share link]") == 3
    assert out.count("[REDACTED signed URL]") == 2
    assert "https://github.com/vertical-cloud-lab/powder-doser" in out


def test_credentials():
    out = red("token ghp_" + "a1B2" * 9 + " and PASSWORD=hunter2Xy9 and "
              "mongodb+srv://user:s3cretPass@cluster0.example.mongodb.net and "
              "Authorization: Bearer abcdefghijklmnop123 and password: $RPI_PASSWORD")
    assert "ghp_" not in out and "hunter2Xy9" not in out and "s3cretPass" not in out
    assert "abcdefghijklmnop123" not in out
    assert "$RPI_PASSWORD" in out  # a reference to a secret, not the secret


def test_tailnet_and_private_values():
    out = red("ssh to doser-pi.tail1a2b3c.ts.net from the lab-net-5g hotspot",
              values=[("Wi-Fi network name", "lab-net-5g")])
    assert "tail1a2b3c" not in out and "lab-net-5g" not in out
    # values inside URL-encoded text are found too
    out = red("switch%20from%20lab-net-5g%20to", values=[("Wi-Fi network name", "lab-net-5g")])
    assert "lab-net-5g" not in out


def test_find_redacted_values_recovers_the_value():
    corpus = "The Pi joined the network corvid-guest at boot, then left."
    redacted = ["The Pi joined the network [REDACTED by review: Wi-Fi network name] at boot, then left."]
    found = redact.find_redacted_values(redacted, corpus)
    assert found == {("by review: Wi-Fi network name", "corvid-guest"): 1}


def test_counts_by_category_and_location():
    r = redact.Redactor(env={})
    r.redact("a@b.org and c@d.org", "#1 comment")
    assert r.by_category["e-mail address"] == 2
    assert r.counts[("e-mail address", "#1 comment")] == 2


def test_config_names_no_private_value():
    cfg = json.loads((ROOT / "paper" / "si_part2" / "config.json").read_text(encoding="utf-8"))
    text = json.dumps(cfg)
    assert red(text) == text  # nothing in the public settings looks like a private value
    for o in cfg["omissions"]:
        assert ("post" in o) != ("session" in o)
        if "post" in o:
            assert o["post"][0] in "cdrvi"
        else:
            assert o["session"].isdigit() and (o.get("replies") == "all" or "reply" in o)
        assert o.get("note", "Left out").startswith("Left out")


# ---- share links go whole, before any other rule (PR #242) ---------------------------------
# A made-up SharePoint recording link of the shape that was half redacted: the Net ID rule
# ran first, split the URL at the Net ID inside its id= parameter, and left the rest of the
# URL, share token included, in the text.
NETID = "jdoe42"
REC = ("https://contoso-my.sharepoint.com/:v:/r/personal/jdoe42_contoso_edu/_layouts/15/stream.aspx"
       "?id=%2Fpersonal%2Fjdoe42%5Fcontoso%5Fedu%2FDocuments%2FRecordings%2FLab%20meeting.mp4"
       "&share=IQBmadeUpShareToken0123456789")


def test_share_link_goes_whole_before_the_net_id_rule():
    out = red(f"@claude please watch {REC}, then summarize.", values=[("Net ID", NETID)])
    assert out == "@claude please watch [REDACTED share link], then summarize."
    assert not redact.leftovers(out)


def test_share_link_in_a_markdown_link_with_spaces():
    out = red("[recording](<https://contoso-my.sharepoint.com/personal/jdoe42_contoso_edu/Documents/"
              "Lab meeting 2026-12-01.mp4?share=IQBabc123def>) and more")
    assert out == "[recording](<[REDACTED share link]>) and more"
    out = red("see https://contoso-my.sharepoint.com/personal/jdoe42_contoso_edu/Documents/Recordings/"
              "Lab meeting-20261201.mp4?csf=1&web=1&e=Ab12Cd then the notes")
    assert out == "see [REDACTED share link] then the notes"


def test_share_link_holding_earlier_marks_and_pieces_after_a_mark():
    out = red("https://contoso-my.sharepoint.com/:v:/g/personal/[REDACTED Net ID]_contoso_edu/EabcDEF?e=XyZ123 ok")
    assert out == "[REDACTED share link] ok"
    out = red("a [REDACTED Net ID]%5Fcontoso%5Fedu%2FDocuments&share=IQxyz12345. Next")
    assert out == "a [REDACTED Net ID]. Next"
    out = red("no scheme: contoso-my.sharepoint.com/:x:/g/personal/jdoe42_contoso_edu/Eab?e=1 (a host alone, "
              "docs.google.com, stays)")
    assert out == "no scheme: [REDACTED share link] (a host alone, docs.google.com, stays)"


def test_printer_serial_and_tailnet_login():
    out = red("Topic: device/01P09A123456789/report\n100.64.0.9   lab-mac   jdoe@   macOS   idle")
    assert "01P09A123456789" not in out and "jdoe@" not in out
    assert "[REDACTED printer serial number]" in out and "[REDACTED tailnet login]" in out
    # not serials or logins: a time stamp, a hash, ssh to a placeholder, a TeX macro, an e-mail
    text = "20261230120000Z, 3d80d60a1b2c3d4, ssh pi@<hostname>, {\\a@}, @claude"
    assert red(text) == text


# ---- the build's last check: leftover pieces (one made-up case each) -----------------------
def test_leftover_share_token():
    assert redact.leftovers("…%2FDocuments&share=IQBmadeUp123456 and") == {"share= token": 1}


def test_leftover_net_id_path():
    assert redact.leftovers("…personal/jdoe42_contoso_edu/Documents/x")["Net ID path"] >= 1
    assert redact.leftovers("[REDACTED share link]%5Fbyu%5Fedu")["Net ID path"] >= 1


def test_leftover_sharepoint_path_beside_a_mark():
    left = redact.leftovers("https://contoso-my.sharepoint.com/:v:/r/personal/[REDACTED Net ID]")
    assert left["SharePoint or OneDrive path beside a redaction mark"] >= 1
    left = redact.leftovers("[REDACTED share link]/_layouts/15/stream.aspx?id=%2F")
    assert left["SharePoint or OneDrive path beside a redaction mark"] >= 1


def test_leftover_printer_serial():
    assert redact.leftovers("subscribed to device/01P09A123456789/report") == {"printer serial number": 1}


def test_leftover_tailnet_login():
    assert redact.leftovers("100.64.0.9  lab-mac  jdoe@  macOS  idle") == {"tailnet login": 1}


def test_no_leftovers_in_clean_text():
    text = ("[REDACTED share link], [REDACTED IP address]/24, [REDACTED Net ID]. ssh pi@<hostname>; "
            "{\\a@}; commit 3d80d60; 2026-12-30 18:00 UTC; @williamulbz @swcharles; jane@example.org")
    assert not redact.leftovers(text)
