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
        assert o["post"][0] in "cdrvi" and o["note"].startswith("Left out")
