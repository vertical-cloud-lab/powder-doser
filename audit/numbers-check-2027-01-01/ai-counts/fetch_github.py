"""Fetch (read-only) the GitHub records used by the ai-counts audit and save them as JSON.

Run from the repo root:
    GH_TOKEN=... python audit/numbers-check-2027-01-01/ai-counts/fetch_github.py

Saves to audit/numbers-check-2027-01-01/ai-counts/raw/:
  issues.json            every issue and pull request (REST /issues?state=all)
  issue_comments.json    every issue/PR conversation comment (REST /issues/comments)
  review_comments.json   every PR line comment (REST /pulls/comments)
  reviews.json           every PR review (REST /pulls/{n}/reviews, one call per PR)
  pulls.json             every pull request (REST /pulls?state=all), for head branch names
  discussions.json       every discussion with its comments and replies (GraphQL)

To keep personal data out of the audit folder, each record keeps only the fields the counts
need, and e-mail-like strings in bodies are replaced by <email>. Bodies of bot-authored
records are dropped (the counts only read bodies written by people).
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = "vertical-cloud-lab/powder-doser"
OUT = Path(__file__).resolve().parent / "raw"
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def gh(args):
    env = dict(os.environ)
    r = subprocess.run(["gh", "api", *args], capture_output=True, text=True, env=env)
    if r.returncode != 0:
        sys.exit(f"gh api failed: {args[0]}: {r.stderr[:300]}")
    return r.stdout


def paginate(path):
    out = gh(["--paginate", "--slurp", path])
    pages = json.loads(out)
    return [x for page in pages for x in page]


def scrub(body, login, typ):
    if body is None:
        return None
    if typ == "Bot" or (login or "").endswith("[bot]"):
        return None
    return EMAIL.sub("<email>", body)


def user(u):
    if not u:
        return {"login": None, "type": None}
    return {"login": u.get("login"), "type": u.get("type")}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    issues = paginate(f"repos/{REPO}/issues?state=all&per_page=100")
    issues_out = []
    for it in issues:
        u = user(it.get("user"))
        issues_out.append({
            "number": it["number"],
            "is_pr": "pull_request" in it,
            "user": u,
            "created_at": it["created_at"],
            "closed_at": it.get("closed_at"),
            "title": it["title"],
            "assignees": [a["login"] for a in it.get("assignees") or []],
            "author_association": it.get("author_association"),
            "body": scrub(it.get("body"), u["login"], u["type"]),
            "comments": it.get("comments"),
        })
    (OUT / "issues.json").write_text(json.dumps(issues_out, indent=1))

    comments = paginate(f"repos/{REPO}/issues/comments?per_page=100")
    c_out = []
    for c in comments:
        u = user(c.get("user"))
        c_out.append({
            "id": c["id"],
            "issue_number": int(c["issue_url"].rsplit("/", 1)[1]),
            "user": u,
            "created_at": c["created_at"],
            "author_association": c.get("author_association"),
            "body": scrub(c.get("body"), u["login"], u["type"]),
        })
    (OUT / "issue_comments.json").write_text(json.dumps(c_out, indent=1))

    rcs = paginate(f"repos/{REPO}/pulls/comments?per_page=100")
    rc_out = []
    for c in rcs:
        u = user(c.get("user"))
        rc_out.append({
            "id": c["id"],
            "pr_number": int(c["pull_request_url"].rsplit("/", 1)[1]),
            "user": u,
            "created_at": c["created_at"],
            "in_reply_to_id": c.get("in_reply_to_id"),
            "body": scrub(c.get("body"), u["login"], u["type"]),
        })
    (OUT / "review_comments.json").write_text(json.dumps(rc_out, indent=1))

    pulls = paginate(f"repos/{REPO}/pulls?state=all&per_page=100")
    p_out = []
    for p in pulls:
        p_out.append({
            "number": p["number"],
            "user": user(p.get("user")),
            "created_at": p["created_at"],
            "merged_at": p.get("merged_at"),
            "head_ref": p["head"]["ref"],
            "base_ref": p["base"]["ref"],
        })
    (OUT / "pulls.json").write_text(json.dumps(p_out, indent=1))

    rv_out = []
    for p in pulls:
        revs = paginate(f"repos/{REPO}/pulls/{p['number']}/reviews?per_page=100")
        for r in revs:
            u = user(r.get("user"))
            rv_out.append({
                "id": r["id"],
                "pr_number": p["number"],
                "user": u,
                "submitted_at": r.get("submitted_at"),
                "state": r.get("state"),
                "body": scrub(r.get("body"), u["login"], u["type"]),
            })
    (OUT / "reviews.json").write_text(json.dumps(rv_out, indent=1))

    # Discussions (GraphQL), with comments and replies.
    q = """
    query($cursor: String) {
      repository(owner: "vertical-cloud-lab", name: "powder-doser") {
        discussions(first: 20, after: $cursor) {
          pageInfo { hasNextPage endCursor }
          nodes {
            number title createdAt author { login __typename } body
            comments(first: 100) {
              nodes {
                createdAt author { login __typename } body
                replies(first: 50) { nodes { createdAt author { login __typename } body } }
              }
            }
          }
        }
      }
    }"""
    cursor = None
    d_out = []
    while True:
        args = ["graphql", "-f", f"query={q}"]
        if cursor:
            args += ["-f", f"cursor={cursor}"]
        data = json.loads(gh(args))["data"]["repository"]["discussions"]
        for d in data["nodes"]:
            def a(x):
                au = x.get("author") or {}
                return {"login": au.get("login"), "type": au.get("__typename")}
            rec = {"number": d["number"], "title": d["title"], "created_at": d["createdAt"],
                   "user": a(d), "body": scrub(d["body"], a(d)["login"], a(d)["type"]),
                   "comments": []}
            for c in d["comments"]["nodes"]:
                cc = {"created_at": c["createdAt"], "user": a(c),
                      "body": scrub(c["body"], a(c)["login"], a(c)["type"]), "replies": []}
                for r in c["replies"]["nodes"]:
                    cc["replies"].append({"created_at": r["createdAt"], "user": a(r),
                                          "body": scrub(r["body"], a(r)["login"], a(r)["type"])})
                rec["comments"].append(cc)
            d_out.append(rec)
        if not data["pageInfo"]["hasNextPage"]:
            break
        cursor = data["pageInfo"]["endCursor"]
    (OUT / "discussions.json").write_text(json.dumps(d_out, indent=1))
    print("issues", len(issues_out), "comments", len(c_out), "review comments", len(rc_out),
          "reviews", len(rv_out), "pulls", len(p_out), "discussions", len(d_out))


if __name__ == "__main__":
    main()
