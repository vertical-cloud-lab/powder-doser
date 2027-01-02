# Where the production-dose records came from

The paper's alloy doses (Section 2.8, "Atomizer doses") rest on these records. Until January 2027
they were only on unmerged branches; they were copied here unchanged (same paths, file modes and
blob hashes) for issue #239, so that the paper's data can be checked from this repository and its
releases alone. Serial logs (`*.log`) and command outputs (`*.out`) are matched by `.gitignore`
and were added with `git add -f`.

| folder | what it records | source branch | last commit on that branch touching it |
|---|---|---|---|
| `production-alsi10mg/` | the 7.9928 g AlSi10Mg dose for an 8 g request (29 Sep 2026) | `claude/issue-164-20260922-1928` | `77b00e0` |
| `production-al4047-9fxeqt/` | the three doses of the 8 g Al 4047 charge (30 Sep 2026) | `claude/issue-164-20260922-1928` | `964ec6c` |
| `production-al4047-atomizer-cups/` | the 7.5 wt% and 15 wt% Al 4047 atomizer cups (19-20 Oct 2026), including the hand-driven steps | `claude/issue-186-20261021-0134` | `f13e6c3` |

Before copying, the 87 files were checked for credentials, IP addresses and network names. None
were found. The READMEs name the MongoDB collection the documents were also uploaded to
(`opt_trials`) and the environment variables a script reads its connection string from; neither
is a credential. One README names the lab camera the livestream frames came from; the same
name is already in several committed run records.

`paper/v2/data/al4047/build_al4047.py` builds the paper's Al 4047 tables from these folders.
