#!/usr/bin/env python3
"""Fetch every issue, pull request and discussion of the repository, with all their posts,
into a JSON cache for build_si_part2.py.

What it saves, per thread: the opening post; every issue comment; for pull requests, every
review (with its body and state) and every review comment (file, line, side, diff hunk, reply
chain); for discussions, every comment and reply. Bodies are the raw Markdown, unredacted, so
the cache must stay outside the repository (default: /tmp/si_part2_cache). build_si_part2.py
redacts everything before it renders.

    GITHUB_READ_TOKEN=... python3 paper/si_part2/fetch_threads.py [--cache DIR]
    python3 paper/si_part2/fetch_threads.py --runs index.csv [--cache DIR]

The second form fetches the GitHub Actions run of each session in the session-log ZIP's
index.csv (event, start time, branch), which build_si_part2.py uses to find the comment that
started each session; it saves runs.json in the cache.

Uses GITHUB_READ_TOKEN, else DEFAULT_WORKFLOW_TOKEN, else GH_TOKEN (read access is enough).
Never prints a token.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO = os.environ.get("SI2_REPO", "vertical-cloud-lab/powder-doser")
API = "https://api.github.com"


def token():
    for k in ("GITHUB_READ_TOKEN", "DEFAULT_WORKFLOW_TOKEN", "GH_TOKEN", "GITHUB_TOKEN"):
        if os.environ.get(k):
            return os.environ[k]
    sys.exit("fetch_threads: no GitHub token in the environment")


def request(url, data=None, tries=5):
    hdr = {"Authorization": f"Bearer {token()}", "Accept": "application/vnd.github+json",
           "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "si-part2-builder"}
    for k in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=hdr)
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r), r.headers
        except urllib.error.HTTPError as e:
            if e.code in (403, 429, 500, 502, 503, 504) and k < tries - 1:
                time.sleep(5 * (k + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if k < tries - 1:
                time.sleep(5 * (k + 1))
                continue
            raise


def paged(path):
    url = f"{API}{path}{'&' if '?' in path else '?'}per_page=100"
    out = []
    while url:
        data, h = request(url)
        out.extend(data)
        url = None
        for part in (h.get("Link") or "").split(","):
            if 'rel="next"' in part:
                url = part[part.index("<") + 1:part.index(">")]
    return out


def graphql(query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode()
    data, _ = request(f"{API}/graphql", data=body)
    if data.get("errors"):
        raise RuntimeError(f"GraphQL errors: {data['errors']}")
    return data["data"]


DISC_Q = """
query($owner:String!, $name:String!, $after:String) {
  repository(owner:$owner, name:$name) {
    discussions(first:20, after:$after, orderBy:{field:CREATED_AT, direction:ASC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        id number title url body createdAt updatedAt closed closedAt
        author { login __typename } authorAssociation category { name }
        comments(first:50) {
          pageInfo { hasNextPage endCursor }
          nodes { id databaseId url body createdAt author { login __typename } authorAssociation isMinimized
            replies(first:50) { pageInfo { hasNextPage endCursor }
              nodes { id databaseId url body createdAt author { login __typename } authorAssociation isMinimized } } }
        }
      }
    }
  }
}"""

MORE_COMMENTS_Q = """
query($id:ID!, $after:String) { node(id:$id) { ... on Discussion {
  comments(first:50, after:$after) { pageInfo { hasNextPage endCursor }
    nodes { id databaseId url body createdAt author { login __typename } authorAssociation isMinimized
      replies(first:50) { pageInfo { hasNextPage endCursor }
        nodes { id databaseId url body createdAt author { login __typename } authorAssociation isMinimized } } } } } } }"""

MORE_REPLIES_Q = """
query($id:ID!, $after:String) { node(id:$id) { ... on DiscussionComment {
  replies(first:50, after:$after) { pageInfo { hasNextPage endCursor }
    nodes { id databaseId url body createdAt author { login __typename } authorAssociation isMinimized } } } } }"""


def discussions():
    owner, name = REPO.split("/")
    out, after = [], None
    while True:
        d = graphql(DISC_Q, {"owner": owner, "name": name, "after": after})["repository"]["discussions"]
        for disc in d["nodes"]:
            comments = disc["comments"]["nodes"]
            pi = disc["comments"]["pageInfo"]
            while pi["hasNextPage"]:
                c = graphql(MORE_COMMENTS_Q, {"id": disc["id"], "after": pi["endCursor"]})["node"]["comments"]
                comments.extend(c["nodes"])
                pi = c["pageInfo"]
            for c in comments:
                rp = c["replies"]["pageInfo"]
                while rp["hasNextPage"]:
                    r = graphql(MORE_REPLIES_Q, {"id": c["id"], "after": rp["endCursor"]})["node"]["replies"]
                    c["replies"]["nodes"].extend(r["nodes"])
                    rp = r["pageInfo"]
            disc["comments"] = comments
            out.append(disc)
        if not d["pageInfo"]["hasNextPage"]:
            return out
        after = d["pageInfo"]["endCursor"]


def runs(index_csv, cache):
    import csv
    out = {}
    path = cache / "runs.json"
    if path.exists():
        out = json.loads(path.read_text(encoding="utf-8"))
    rows = list(csv.DictReader(open(index_csv, encoding="utf-8", newline="")))
    for i, row in enumerate(rows):
        rid = row["run_url"].rstrip("/").split("/")[-1]
        if rid in out:
            continue
        try:
            d, _ = request(f"{API}/repos/{REPO}/actions/runs/{rid}")
        except urllib.error.HTTPError as e:
            out[rid] = {"error": e.code}
            continue
        keep = ("id", "name", "event", "status", "conclusion", "created_at", "run_started_at",
                "updated_at", "head_branch", "display_title", "path", "run_attempt", "html_url")
        out[rid] = {k: d.get(k) for k in keep}
        out[rid]["actor"] = (d.get("actor") or {}).get("login")
        out[rid]["triggering_actor"] = (d.get("triggering_actor") or {}).get("login")
        if i % 50 == 0:
            print(f"runs: {i}/{len(rows)}", flush=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"runs: {len(out)} saved to {path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="/tmp/si_part2_cache")
    ap.add_argument("--runs", metavar="INDEX_CSV", help="fetch the Actions run of each session")
    a = ap.parse_args()
    cache = Path(a.cache)
    cache.mkdir(parents=True, exist_ok=True)
    if a.runs:
        return runs(a.runs, cache)
    o = f"/repos/{REPO}"
    t0 = time.time()
    issues = paged(f"{o}/issues?state=all&sort=created&direction=asc")
    print(f"issues and pull requests: {len(issues)}", flush=True)
    pulls = paged(f"{o}/pulls?state=all&sort=created&direction=asc")
    print(f"pull requests: {len(pulls)}", flush=True)
    comments = paged(f"{o}/issues/comments?sort=created&direction=asc")
    print(f"issue comments: {len(comments)}", flush=True)
    rcomments = paged(f"{o}/pulls/comments?sort=created&direction=asc")
    print(f"review comments: {len(rcomments)}", flush=True)
    reviews = {}
    for p in pulls:
        reviews[str(p["number"])] = paged(f"{o}/pulls/{p['number']}/reviews")
    print(f"reviews: {sum(len(v) for v in reviews.values())}", flush=True)
    discs = discussions()
    print(f"discussions: {len(discs)}, comments {sum(len(d['comments']) for d in discs)}", flush=True)
    logins = sorted({i["user"]["login"] for i in issues} | {c["user"]["login"] for c in comments}
                    | {c["user"]["login"] for c in rcomments}
                    | {(r.get("user") or {}).get("login") for v in reviews.values() for r in v if r.get("user")}
                    | {d["author"]["login"] for d in discs if d.get("author")}
                    | {c["author"]["login"] for d in discs for c in d["comments"] if c.get("author")}
                    | {r["author"]["login"] for d in discs for c in d["comments"]
                       for r in c["replies"]["nodes"] if r.get("author")})
    users = {}
    for login in logins:
        if login.endswith("[bot]") or login in ("Copilot",):
            continue
        try:
            u, _ = request(f"{API}/users/{login}")
            users[login] = {"name": u.get("name"), "type": u.get("type")}
        except urllib.error.HTTPError:
            users[login] = {"name": None, "type": None}
    print(f"users: {len(users)}", flush=True)
    meta = {"repo": REPO, "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "seconds": round(time.time() - t0)}
    for name, obj in (("issues", issues), ("pulls", pulls), ("issue_comments", comments),
                      ("review_comments", rcomments), ("reviews", reviews),
                      ("discussions", discs), ("users", users), ("meta", meta)):
        (cache / f"{name}.json").write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
    print(f"saved to {cache} in {meta['seconds']} s")


if __name__ == "__main__":
    main()
