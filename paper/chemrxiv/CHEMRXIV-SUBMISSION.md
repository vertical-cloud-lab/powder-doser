# ChemRxiv: what to enter in the submission form

Prepared 30 Dec 2026 (PR #240), and updated the same day after the v1.0.0 release (PR #242).
**Nothing has been posted.** ChemRxiv posts the PDF exactly as
uploaded, asks authors not to use journal templates or logos, and asks that any use of AI be
disclosed in the text. The runner cannot open chemrxiv.org (403), so the form's exact prompts
and pick-lists below are from the request in PR #240, not read off the form; use the closest
option the form offers.

**arXiv.** The arXiv submission of this paper was on hold and was never posted. Sterling asked
arXiv to withdraw it on 29 December 2026, Utah time (request MOD-124630). Sterling decided on
30 Dec 2026 to post on ChemRxiv without waiting for arXiv to confirm the withdrawal, so nothing
below waits for it. If the form asks whether the work is on another preprint server, it is not.

## Files

| Upload as | File |
|---|---|
| Main manuscript (PDF) | [`powder-doser-chemrxiv.pdf`](powder-doser-chemrxiv.pdf) (plain one-column layout, figures next to their text, every image at 600 ppi as placed) |
| Supplementary material | [`powder-doser-chemrxiv-SI.pdf`](powder-doser-chemrxiv-SI.pdf) (the same file as `paper/si.pdf`) |
| Supplementary material | [`../si_part2.pdf`](../si_part2.pdf), "Supplementary Information, Part 2: design discussion and AI sessions": every issue, pull request and discussion of the repository through 28 December 2026, and the replies of the 496 Claude Code sessions archived on Zenodo, each under the comment that started it. Its title page names no journal, so the journal and the preprint use the same file. |

SI Part 2:

- **File size: not checked.** Nobody has checked ChemRxiv's limit on the size of a supplementary
  file. SI Part 2 is 21.3 MB (1,580 pages); [`../submission/dd-upload/FILES.md`](../submission/dd-upload/FILES.md)
  has its checksum.
- **Posts by other people.** Part 2's title page and reading guide say: "Posts by people other than the authors are reproduced from the public repository. They remain their authors' own and are not covered by this article's license." So the
  CC BY 4.0 license chosen below covers the authors' work, not those posts. The repository's
  README and SI Section S15 say the same, and nothing in the paper, the SI or this guide says
  otherwise (checked 30 Dec 2026, PR #242).
- **Left out of Part 2,** each marked in place: three passages that looked up private
  individuals, and judgments of whether a named person earned authorship, with the agents'
  reviews of people's contributions made for that purpose.
- **Built by** [`../si_part2/build_si_part2.py`](../si_part2/build_si_part2.py), from the GitHub API
  and the session-log ZIP on Zenodo, not by `make_chemrxiv.py`. Rebuild it only if the threads
  or the redaction rules change.
- **Not uploaded:** `powder-doser-ai-session-logs.zip`. The paper no longer says it is supplied
  with the article (Sterling, 30 Dec 2026, PR #242). The complete logs are on Zenodo
  ([10.5281/zenodo.25776443](https://doi.org/10.5281/zenodo.25776443); concept DOI
  10.5281/zenodo.25776442), and the paper says they are <!-- session-logs -->archived on Zenodo, with their tool calls, at <https://doi.org/10.5281/zenodo.25776443>, and their prompts and replies are printed in Part 2 of the SI, with the discussion in the repository's issue, pull-request and discussion threads<!-- /session-logs -->.

The two PDFs are built from the journal source by [`make_chemrxiv.py`](make_chemrxiv.py), which reads
the text, title block and abstract from `paper/main.tex`, so this version has no text of its
own to keep up to date. [`SOURCES.sha256`](SOURCES.sha256) records what each build used, and
`python3 paper/chemrxiv/make_chemrxiv.py --check` fails if `main.tex`, the SI, a table, a
figure or the bibliography has changed since; `make_dd_upload.py` and
`scripts/tests/test_chemrxiv_in_sync.py` run that check. After any change to the paper,
rebuild `si.pdf` and `main.pdf`, then run `python3 paper/chemrxiv/make_chemrxiv.py`.

## Fields

| Field | Enter |
|---|---|
| Content type | Working paper |
| Title | `An open-source powder doser for autonomous alloy discovery, designed by engineers and modelled by AI agents` |
| Keywords | powder dosing; open-source hardware; self-driving laboratories; laser powder bed fusion; alloy discovery; AI-assisted design; generative CAD |
| Subject areas (suggested) | Materials Science; Chemical Engineering and Industrial Chemistry; Analytical Chemistry (automated weighing); Theoretical and Computational Chemistry (artificial intelligence), if the form offers it as a subject |
| License | CC BY 4.0 (SI Part 2 says that posts by people other than the authors are not covered; see "SI Part 2" above) |
| Ethics | Not relevant: no human participants, human data, animals or field samples |
| Conflicts of interest | None. (The same statement is in the paper.) |
| Funding | None to name (the paper says the work received no specific grant) |
| AI use | Disclosed in the text: the Acknowledgements name each tool, model, period and task; Section 2.2 and Table 5 describe the AI-assisted design; SI Section S15 lists every AI tool used. The Claude Code session logs are <!-- session-logs -->archived on Zenodo, with their tool calls, at <https://doi.org/10.5281/zenodo.25776443>, and their prompts and replies are printed in Part 2 of the SI, with the discussion in the repository's issue, pull-request and discussion threads<!-- /session-logs --> |
| Journal submission | Prepared for *Digital Discovery*; enter it here if the form asks and it has been submitted |

**Abstract** (245 words, 1,588 characters; the same text as `main.tex`, with TeX removed;
`make_chemrxiv.py` checks that it still matches):

```
Additive manufacturing of aerospace alloys depends on rapid, reproducible exploration of powder feedstocks, yet metering and blending dry metal powders remains largely manual in research laboratories. Commercial dispensers are costly and closed to modification, and we found no open-source powder doser tested on feedstocks for laser powder bed fusion (L-PBF). We developed an open-source, low-cost, modular powder doser for a self-driving materials-discovery loop in which dosed powders feed ultrasonic atomization and L-PBF. The first module, a single channel built from 3D-printed parts and off-the-shelf electronics, cost under $200 plus an analytical balance, whereas commercial dosing systems cost tens of thousands of dollars. In closed loop, every 1 g dose on seven of 13 tested powders landed within ±5% of the target; smaller doses were less reliable. With a revised procedure that steps the tilt down as the cup fills, all 20 completed 2 g doses of AlSi10Mg landed within ±5%, 11 of them within ±1 mg. The doser also ran in a glove box under an AI agent's control, and filled atomizer charges with AlSi10Mg and with Al 4047 from our own atomizer. Its parts were designed by engineers and, from April to July 2026, modelled by AI agents (GitHub Copilot, mostly with Claude Opus 4.7–4.8; Zoo Design Studio's Zookeeper): engineers supplied dimensions, sketches, and manufacturing constraints; AI modelled the parts as editable parametric scripts; and engineers reviewed, printed, and iterated. AI was most effective as a modelling assistant rather than an autonomous design agent.
```

## Authors

In this order. Sam and Sterling are the corresponding authors, as in the paper.

| # | Name | E-mail | Institution(s), in order | ORCID |
|---|---|---|---|---|
| 1 | Sam Charles | samuelwcharles@gmail.com | Department of Mechanical Engineering, Brigham Young University, Provo, UT, USA | Ask Sam |
| 2 | Will Mulberry | Ask Will | Department of Mechanical Engineering, Brigham Young University, Provo, UT, USA | Ask Will |
| 3 | Luke Winters | Ask Luke | Department of Mechanical Engineering, Brigham Young University, Provo, UT, USA | Ask Luke |
| 4 | Sterling G. Baird | sterling.baird@byu.edu | 1. Acceleration Consortium, University of Toronto, Toronto, ON, Canada; 2. Department of Mechanical Engineering, Brigham Young University, Provo, UT, USA | 0000-0002-4491-6876 |

## Before posting

- [ ] All four authors agree to posting, and to the CC BY 4.0 license, which cannot be changed later.
- [x] Sterling approves releasing `powder-doser-ai-session-logs.zip` (30 Dec 2026; published on
  Zenodo, [10.5281/zenodo.25776443](https://doi.org/10.5281/zenodo.25776443)).
- [ ] SI Part 2 ([`../si_part2.pdf`](../si_part2.pdf)) is uploaded as supplementary material. The
  paper says the prompts, replies and discussion are printed in it.
- [x] The v1.0.0 release is tagged and archived on Zenodo (30 Dec 2026): tag `v1.0.0` on `main`
  at `0c5f113` (PR #97's merge), version DOI
  [10.5281/zenodo.25778515](https://doi.org/10.5281/zenodo.25778515), four creators,
  CERN-OHL-P-2.0, and one file, `powder-doser-v1.0.0.zip`, which holds the 2,145 files of the tag.
  The concept DOI 10.5281/zenodo.25015652 now resolves to v1.0.0. The Data availability statement
  and reference 59 give the version DOI, and the concept DOI for all versions. Checked against
  `main` and the tag on 30 Dec 2026 (PR #242), the parts of the PDF and SI that did not hold
  before the release now hold:
  - Data availability: the data "in its archived release on Zenodo", the code "at the same
    repository and release" and "version 1.0.0". Reference 59 now reads "version 1.0.0" with the
    version DOI, in place of "this study used version 1.0.0".
  - Data availability: CERN-OHL-P-2.0 and CC BY 4.0 and "the repository's README says which files
    each license covers": `LICENSE-HARDWARE.txt`, `LICENSE-DATA.txt` and the README's "Licenses"
    table are on `main` and in the tag.
  - Every file under `paper/` that the PDF or SI names (4 sentences in the main text and 16 in the
    SI), and every other repository path they name, is on `main` and in the tag, except
    `mount_plate.step` in SI Table S3, which links on purpose to the file at commit `debe299`
    (pull request #51); that link resolves.
  - The project page was deployed from `0c5f113` and shows the current Fig. 2 ("April to December
    2026").
- [x] `python3 paper/chemrxiv/make_chemrxiv.py --check` passes (30 Dec 2026, after the rebuild in
  PR #242). Run it again after any change to the paper.
- [ ] If the paper has been submitted to *Digital Discovery*, tell the journal about the preprint
  and give its DOI.
