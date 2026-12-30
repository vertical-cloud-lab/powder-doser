# Decisions before submission (2026-10-10)

**How to use this file.** Open it in the GitHub editor
([edit link](https://github.com/vertical-cloud-lab/powder-doser/edit/copilot/draft-base-manuscript/paper/submission/SUBMISSION-DECISIONS.md)),
change `[ ]` to `[x]` for your answers, add anything extra after **Notes:**, and
commit straight to the branch. Then ask `@claude` on PR #97 to implement it.

- **Choose one** means tick a single box; **choose any** means tick as many as apply.
- Ticked boxes show what the draft does **now**. Leave them ticked to keep that, or
  move the tick to change it.
- Questions with nothing ticked are facts or choices only the team can supply.

The background for most items is the guidelines audit,
[`GUIDELINES-AUDIT.md`](GUIDELINES-AUDIT.md). **Item 9 is urgent** (credentials in public files). Items 1, 5, 10 and 16 matter most after that.

> **Decided, 30 Dec 2026 (Sterling, PR #240).**
>
> - **AI session logs (item 9):** approved for publication. They are published on Zenodo under
>   CC BY 4.0, with the paper's four authors as creators: version DOI 10.5281/zenodo.25776443,
>   concept DOI 10.5281/zenodo.25776442. `\sessionlogs` gives the version DOI, and the data
>   statement cites the record (reference 60).
> - **Preprint (item 15):** withdraw from arXiv and post on ChemRxiv. The arXiv submission was on
>   hold and was never posted; Sterling asked arXiv to withdraw it on 29 December 2026, Utah time
>   (request MOD-124630). Post on ChemRxiv without waiting for arXiv to confirm the withdrawal.
>   The cover letter now says the authors plan to post a preprint on ChemRxiv. `paper/arxiv/` is
>   left as it is.
> - **Acknowledgements:** they stay as written. Sterling: "we don't need permission from Xavier
>   and Brandon".
> - **AI and images:** the statement that no images were generated or edited with AI is right. AI
>   was used only for 3D modelling; the figures show renders of that geometry, which the team
>   could make itself ("We're just using it for actual 3D modeling. Something we could render
>   ourselves."). DD's confirmation for AI tools used to create figures does not apply, so the
>   cover letter's optional confirmation stays commented out.
> - **Suggested referees (item 16):** they stay where they are, in the public `DD-SUBMISSION.md`.

> **Decided, 29 Dec 2026 (Sterling, issue #239).** Submit to *Digital Discovery* as a regular
> Full Paper; the arXiv hold doesn't block it. Item 3: the Acceleration Consortium first for
> Sterling, then BYU. Item 5: CERN-OHL-P-2.0 (hardware), CC BY 4.0 (data), MIT (code). Item 6: no
> funding to name, and no "funding acquisition" role. Item 8: blur logos with a plain blur and say
> so in the captions. Item 12: add the comparison. Item 14: no conflicts. Release: a corrected
> v1.0.0 with the four authors after #97 merges. All applied in PR #240, which also has the
> release notes ([`RELEASE-v1.0.0.md`](RELEASE-v1.0.0.md)) and the submission package
> ([`DD-SUBMISSION.md`](DD-SUBMISSION.md)).

> **Decided, 28 Nov 2026 (Sterling, PR #97).** Item 1: four authors (Sam, Will, Luke and
> Sterling); Carl Robison and Gage Erickson are thanked in the Acknowledgements, with what
> each did. Item 15: an arXiv preprint, posted before the journal submission (bundle in
> [`../arxiv/`](../arxiv/)). Both are applied in `main.tex`, `si.tex`, the cover letter and the
> arXiv version.

> **Update, 10 Oct 2026 (later session).** The submission package for the New Hardware
> Developments collection (due 13 Nov) is now in this folder: every remaining human TODO with
> its owner ([`HUMAN-TODOS.md`](HUMAN-TODOS.md)), the proposed CRediT roles with evidence
> ([`CREDIT.md`](CREDIT.md)), the ESI checklist ([`ESI-CHECKLIST.md`](ESI-CHECKLIST.md)) and
> the dated plan ([`SUBMISSION-PLAN.md`](SUBMISSION-PLAN.md)). Item 2 now refers to the
> roles in `CREDIT.md`, which replace the June roles quoted below.

---

## A. Authors

### 1. Author list

**Choose one.** RSC follows the ICMJE criteria: every author must have contributed
substantially to the design, data or analysis, **and** critically reviewed the draft,
**and** approved the final version, **and** agreed to be accountable for the work.
Contributors who don't meet all four go in the Acknowledgements. Author changes after
submission are "only considered in exceptional circumstances" and need everyone's
agreement, so it is worth settling now.
([RSC author responsibilities](https://www.rsc.org/publishing/journals/processes-and-policies/author-responsibilities))

What the repository records, 23 Apr to 10 Oct 2026. Printing, assembly, bench work,
lab time, Slack and meetings are **not** recorded on GitHub, so treat this as one input
only.

| Author | GitHub | Issues opened | Comments | Commits (own or AI-made on their request) | Requests to AI agents | Active |
|---|---|---|---|---|---|---|
| Sam Charles | swcharles | 28 | 259 | 169 | 160 | 7 May–8 Oct |
| Will Mulberry | williamulbz | 16 | 210 | 83 | 83 | 7 May–9 Oct |
| Luke Winters | lbwinters | 7 | 109 | 14 | 48 | 3 Jun–9 Oct |
| Carl Robison | carl-robison | 0 | 6, all on #116 | 0 | 0 | 30 Jun–9 Jul |
| Gage Erickson | gage-erickson | 0 | 0 | 0 | 0 | assigned himself to #116 (15 Jul) |
| Sterling G. Baird | sgbaird (and two alt accounts) | 51 | 692 | 447 | 436 | 23 Apr–10 Oct |

- Carl's comments include hand tests of eight powders with videos
  ([#116](https://github.com/vertical-cloud-lab/powder-doser/issues/116#issuecomment-4877520306)),
  which later analyses cite.
- Gage's doser-related comments are in `byu-vcl` (sizing a glove box for the doser,
  auger capacity and particle size), and #163 credits him with the angle-of-repose idea.
- The CRediT roles in the draft were written by an AI agent on 11 Jun, before Carl or
  Gage had any recorded activity. They now use standard CRediT names (item 2).

- [ ] Keep all six authors
- [x] Four authors: Sam, Will, Luke and Sterling; thank Carl and Gage in the Acknowledgements (current)
- [ ] Five authors: keep Carl; thank Gage in the Acknowledgements
- [ ] Other (Notes)

**Notes:** Decided by Sterling on PR #97, 28 Nov 2026, for the arXiv preprint and the
journal version alike. The Acknowledgements thank Carl Robison for testing eight powders by
hand with videos, and Gage Erickson for sizing a glove box for the doser, discussing auger
capacity and particle size, and suggesting the angle of repose (evidence in
[`CREDIT.md`](CREDIT.md)). `CITATION.cff` and `.zenodo.json` now list the same four authors (issue #239); the
archived v0.1.0 on Zenodo still lists six, which the corrected v1.0.0 fixes.

### 2. Author roles (CRediT)

**Update, 29 Dec 2026 (issue #239):** "funding acquisition" is removed from S.G.B.'s roles, since
there is no funding to name (item 6).

**Choose one.** The roles now read: S.C. conceptualization, methodology, investigation,
validation, writing – original draft. W.M. investigation, validation. L.W. investigation,
software. C.R. investigation, resources. G.E. investigation, resources. S.G.B.
conceptualization, supervision, funding acquisition, writing – review & editing.
("CAD review" became validation and "hardware fabrication" became resources.) Anyone
who reviewed the draft should also get writing – review & editing.

- [x] Keep these roles (current)
- [ ] Change them (who gets what, in Notes)

**Notes:**

### 3. Sterling's affiliations

**Choose one.** Your 21 Jun note on PR #103 asked for the Acceleration Consortium as
an additional affiliation, so the draft now lists it, in the form used on your Honegumi
paper.

- [ ] BYU Mechanical Engineering, plus Acceleration Consortium, University of Toronto,
  80 St George St, Toronto, ON M5S 3H6, Canada
- [x] Acceleration Consortium, University of Toronto, first, then BYU Mechanical Engineering
  (Sterling, issue #239; the other three authors stay at BYU)
- [ ] BYU Mechanical Engineering only

### 4. Sam's e-mail

**Choose one.** Your 8 Oct answer chose Sam's commit address; your 21 Jun note on
PR #103 gave a student address.

- [x] samuelwcharles@gmail.com (current)
- [ ] swc19@student.byu.edu

---

## B. Required by the journal, needs your input

### 5. Licences

**Choose one for the hardware, one for the data.** The repository has only an MIT
licence. The DD guidelines state "a strong preference for open-source hardware
licenses, such as the CERN Open Hardware License", and the Data availability statement
currently says only "an open license (see the repository)". Code stays MIT.

- [ ] Hardware: CERN-OHL-S-2.0 (strongly reciprocal: modified designs must stay open)
- [ ] Hardware: CERN-OHL-W-2.0 (weakly reciprocal)
- [x] Hardware: CERN-OHL-P-2.0 (permissive, like MIT) (Sterling, issue #239)
- [ ] Hardware: keep MIT for everything

- [x] Data: CC BY 4.0 (Sterling, issue #239)
- [ ] Data: CC0
- [ ] Data: keep MIT

**Notes:** Applied in PR #240: `LICENSE-HARDWARE.txt` (CERN-OHL-P-2.0), `LICENSE-DATA.txt`
(CC BY 4.0), `LICENSE` (MIT) unchanged, a README table of which files each covers, the Data
availability statement, `CITATION.cff` and `.zenodo.json`. Zenodo takes one licence per record,
so `.zenodo.json` gives `cern-ohl-p-2.0` and names all three in the description.

### 6. Funding

**Choose one.** The draft said the work was "supported in part by a Utah NASA Space
Grant Consortium undergraduate fellowship". Your 21 Jun note said there is no NASA
Space Grant funding, so that sentence is gone, and the paper now names no funder.
RSC asks authors to "declare all sources of funding", with grant numbers.

- [x] No specific funding (Sterling, issue #239). RSC gives no set wording, so the Acknowledgements
  use the common one: "This research received no specific grant from any funding agency in the
  public, commercial, or not-for-profit sectors."
- [ ] Funded by (funder and grant number in Notes)

**Notes:** "Funding acquisition" is removed from S.G.B.'s CRediT roles.

### 7. Safety

**Choose any.** RSC requires hazards to be stated "very clearly". The new Safety
subsection warns readers about combustible fine metal and silicon dust, barium
chloride, breathable dusts, AIBN and pinch points. It does not say what the team did.

- [x] Keep the hazard warnings (current)
- [ ] Add the precautions the team actually used (PPE, fume hood, dust handling, storage; in Notes)

**Notes:**

### 8. Brand names in figures

**Applied, 29 Dec 2026 (PR #240).** Every photograph in the paper was checked (the SI has none).
`paper/v2/brand_blur.py` applies a plain Gaussian blur, with no AI, to: the balance maker's logo
and model number (Figs. 1a and 5c), the solenoid's and a servo's makers' labels (Figs. 1a, 2a and
3a), the balance names and two background logos in the glove-box photo (Fig. 2a), and a bottle
label (Fig. 5b). The asset files are unchanged, and the captions say what is blurred.

**Choose one.** DD: "Figures including logos, trademarks or brands names ... should not
be used." The balance model is gone from Fig. 1e, but the photo in Fig. 1b shows a
METTLER TOLEDO logo on the balance in the glove box. Cropping would cut the doser.

- [x] Blur the logo with a plain (non-AI) blur and say so in the caption (Sterling, issue #239)
- [ ] Use another photo or video frame without a visible logo (which one, in Notes)
- [ ] Leave it and let the editor decide

**Notes:**

### 9. AI session logs: the archive, and credentials found in them (urgent)

**Status.** DD requires "log files that include the inputs and outputs used in their
study". GitHub deletes Actions logs and artifacts 90 days after each run, and logs for
runs before about 11 July (the Copilot sessions that modelled the AI parts) already
return "410 Gone". This session downloaded everything still available: the job logs of
404 of the 1051 runs since 11 July (most of the rest were skipped runs that never had a
log) and all 290 Claude Code session transcripts (`claude-execution-log` artifacts),
about 760 MB. They are attached to an **unpublished draft release**,
[AI session logs archive](https://github.com/vertical-cloud-lab/powder-doser/releases/tag/untagged-23140c2b784562c3fbb0),
which only people with write access can see. The paper says the April to early-July logs
expired, and that the later ones will be archived in a separate record once a review of their
contents is complete; it no longer says they are in the repository or its release, and it points
to what is public now, the prompts and replies in the issue and pull-request threads (29 Dec).

**Credentials found.** Job logs are masked, but artifacts are not. A scan of the
downloads for this repository's secrets found a credential for the test Pi and an old
database connection string in a few Claude transcripts (and one job log) that are still
on GitHub, plus the Pi's tailnet name in many transcripts. Which runs they are in is
listed only in the draft release's notes, which only people with write access can see.
Every archived copy is redacted (`<REDACTED:...>`), but the originals on GitHub can be
downloaded by any signed-in GitHub user until they expire.

**Choose any.**

- [ ] Change the Pi's password, then update its repository secret
- [ ] Rotate the database password named in the release notes, if it still works
- [ ] Delete the affected runs' artifacts and logs from GitHub now (the redacted copies stay in the archive)

**Archive. Choose one.**

- [ ] Keep it as a draft until the Zenodo release, then upload the assets there
- [ ] Publish the release now (this creates a tag) and include it in the Zenodo release
- [x] Other (Notes)

**Notes:** Sterling (29 Dec): the logs go in their own Zenodo record, after a re-scan that isn't
finished, and are not part of v1.0.0. Until that record's DOI exists, the paper doesn't say the
logs are in the repository or the release.

**Update, 30 Dec 2026 (PR #240).** Sterling: "I want the AI session logs as SI". They are
collected, redacted, reviewed and packed in one file, `powder-doser-ai-session-logs.zip`
(43 MB): 496 Claude Code sessions run by GitHub Actions in this repository, 30 July to December
2026, with an `index.csv` of each session's run link, starting model, every model that replied,
counts and checksum. (Corrected later on 30 Dec: the first count, 529 sessions in 45 MB, included
33 second copies of the same sessions; Sterling rebuilt the ZIP and recounted.) It is held
outside the repository until Sterling approves releasing it, and is not part of v1.0.0. The
paper, SI Section S15, the cover letter, the README, `.zenodo.json`, the release notes and both
submission guides now say the logs are "supplied with the article as a supplementary file
(`powder-doser-ai-session-logs.zip`)". That phrase is defined once, as `\sessionlogs` in
`paper/ai_session_logs.tex`; to add a Zenodo DOI later, edit it there and run
`python3 paper/submission/sync_session_logs.py`. Both guides list the ZIP as an upload; nobody
has checked the journal's or ChemRxiv's file-size limit.

**Update, later on 30 Dec 2026 (PR #240).** Sterling approved publishing the logs, and the ZIP is
published on Zenodo under CC BY 4.0 with the four authors as creators
([10.5281/zenodo.25776443](https://doi.org/10.5281/zenodo.25776443), the version DOI; concept DOI
10.5281/zenodo.25776442). It is no longer held back. `\sessionlogs` now reads "supplied with the
article as a supplementary file (`powder-doser-ai-session-logs.zip`) and archived on Zenodo at
https://doi.org/10.5281/zenodo.25776443", and the data statement cites the record
(`Charles2026SessionLogs`, reference 60), as RSC encourages for datasets.

**Update, 30 Dec 2026 (PR #242).** Sterling: the SI should hold the AI sessions *and* the
technical discussion on GitHub as a PDF, not a ZIP, including comments that people wrote to each
other without starting an agent. SI Part 2 (`paper/si_part2.pdf`, built by
`paper/si_part2/build_si_part2.py`) prints every issue, pull request and discussion through
28 December 2026 with all their posts, and each of the 496 sessions' prompts and replies under
the comment that started it; the tool calls, their output and the thinking text stay in the ZIP
on Zenodo. The ZIP is no longer a supplementary file: `\sessionlogs` now says the logs are
archived on Zenodo with their tool calls and that their prompts and replies are printed in
Part 2 with the discussion, and both guides list Part 2 as the upload. The paper said the
sessions ran "from 30 July"; the first one started on 29 July 2026 (20:01 UTC), and the ZIP's
file names begin `2026-07-30` only because the run IDs start with 30. Corrected in the paper and
the SI.

**Update, later on 30 Dec 2026 (PR #242).** From Sterling's check of the first full build: share
links are now redacted whole (two SharePoint links had kept their ends), the printer's serial
number is redacted, and the build stops on any leftover piece of a share link, a Net ID path, a
printer serial or a tailnet login. Judgments of whether a named person earned authorship, with the
agents' reviews of people's contributions made for that purpose, are left out and marked
`[Left out: discussion of a person's contributions]`. Part 2's title page and guide, SI Section
S15 and the README say: "Posts by people other than the authors are reproduced from the public
repository. They remain their authors' own and are not covered by this article's license." Two
build options are ready but not used: `--leave-out-threads` (leaving out #26, #27 and #40 to #43
would save 19 of 1,577 pages) and `--authors-only`.

### 10. Files the paper cites that are not on `main`

**Choose any.** A Zenodo archive of `main` would miss them.

- [ ] Merge PR #74 (the 128-entry design log)
- [ ] Merge PR #170 (Fusion 360 STEP files, full parts list, assembly views)
- [ ] Copy the AI-modelled CAD from its design branches into `main`
- [ ] Add the board files of the PCB on the tested rig, and a wiring diagram
- [ ] Make the Onshape document public (it was private on 8 Oct)

**Status, 30 Dec:** PR #241 is merged too (`c60b4a1`), and all of it is in the v1.0.0 tag and
its Zenodo archive (10.5281/zenodo.25778515).

**Status, 29 Dec:** #74 and #170 are merged. PR #241 (open) adds the AI-modelled CAD
(`cad/ai-modeled/`), the 27 later raw runs, and the controller and drivers that ran. No PCB
board files or wiring diagram exist in the repository yet: the paper claims only the Gerber
files, and asks Luke and Will for the rest. Every per-part Onshape document linked from the
project page answers Onshape's public API without a login; only the multi-doser drafts (v7 to
v10) are private, and the paper doesn't cite them.

### 11. Zenodo DOI and code version

**Choose one.** DD wants DOIs for the current and archived code versions in the Data
availability statement, at the latest at acceptance. The draft says a release "was
archived on Zenodo" at submission, with a placeholder DOI.

- [x] Archive at submission (current text)
- [ ] Archive at acceptance, and say so in the statement

**Notes:** v0.1.0 was archived on 9 Dec 2026 (concept DOI 10.5281/zenodo.25015652, version DOI
10.5281/zenodo.25015653), with six creators. The Data availability statement now gives the concept
DOI. Sterling (issue #239): a corrected v1.0.0 with the four authors comes after #97 merges; its
notes and metadata are ready in [`RELEASE-v1.0.0.md`](RELEASE-v1.0.0.md) and `.zenodo.json`. Add its
version DOI to the statement when it exists.

**Status, 30 Dec:** v1.0.0 is published (tag on `main` at `0c5f113`), with version DOI
[10.5281/zenodo.25778515](https://doi.org/10.5281/zenodo.25778515) under the same concept DOI. The
Data availability statement and `Charles2026Release` give the version DOI, and the concept DOI for
all versions, as DD asks for "DOIs for both the most recent and archived versions" (PR #242).

### 12. Comparison with commercial dosers

**Choose one.** The DD hardware editorial (Hein and Schrier, 2024) asks for "at a
minimum, an analysis of capabilities, cost, adaptability, and construction time". The
draft compares cost only, and its commercial price range has no source.

- [x] Add an SI table (capabilities, dose range, price with sources, build time) and one sentence in the main text (Sterling, issue #239)
- [ ] Leave as is

**Done, 29 Dec 2026 (PR #240).** SI Section "Comparison with commercial and open-source
dosers" (Table `tbl:compare`) sets the doser beside the METTLER TOLEDO XPR automatic balance
(formerly Quantos), CHRONECT XPR and Chemspeed CRYSTAL POWDERDOSE, using what the makers
publish. No maker publishes a price, so the table gives US federal purchase prices from
USAspending.gov award records, checked against its API: \$43,665 to \$78,255 for single-balance
METTLER TOLEDO systems (2009 to 2021) and \$30,120 for a Chemspeed dispensing unit (2019). No
source supports the old "\$30k-\$300k", so the main text, abstract and cover letter now use the
sourced figures. **Still open:** the two open designs (Jiang *et al.* 2023; Hernández-del-Valle
*et al.* 2024) are described in words only, because their papers sit behind a bot check that
the runner can't pass. Someone with a browser can add their dose range, cost and build time
as rows. **Powder Ranger, added 29 Dec 2026 (#240):** its preprint (ChemRxiv, posted 23 Dec
2026, DOI 10.26434/chemrxiv.15014848/v1) is now cited in the Introduction and has a row in the
SI table, taken from the abstract in its Crossref record only; its ChemRxiv page and PDF sit
behind the same bot check, so the paper says nothing about what it lacks or did not test.
**Corrected from its full text, 30 Dec 2026 (#240):** Sterling read the 14-page preprint in a
browser. The author order is the preprint's (Rui Zhang first, Alán Aspuru-Guzik last; Crossref
has Aspuru-Guzik first), and the repository (the-matter-lab/powder_ranger, MIT) is cited too.
Dose size is no longer given as a difference: besides the 50-500 mg accuracy tests it timed
sodium bicarbonate from 20 mg to 1 g. Its nine powders include no metal, so the abstract's
"no open-source powder doser tested on feedstocks for laser powder bed fusion" stands. SI
Section S3 and Table S6 now give its powders, accuracy, costs, times (beside ours, with the
caveats) and its haptic motors, and the main text's limits section says what to take from it
(vibration, a second helix) and where the designs differ.
A new search for 2025-2026 open powder dosers added two more screw-based designs, cited in
the Introduction and SI: SALSA (*Digital Discovery* 2026, 10.1039/d5dd00516g) and the
powder-dispensing module in Pelkie *et al.* (ChemRxiv 2025, 10.26434/chemrxiv-2025-zhkrf),
with its repository. The abstract now says "no open-source powder doser", because an
open-source L-PBF machine exists (Kjer *et al.*, *Rapid Prototyping Journal* 2024).

### 13. A "hello world" first test

**Choose one.** The same editorial says authors "must provide a minimal 'hello world'
style example experiment".

- [ ] Add one to the SI build guide: run protocol C on salt (expect about 146 mg per
  revolution), then dose 1.000 g (expect within ±50 mg), with the commands to type
- [ ] Leave as is

### 14. Conflicts and free access

**Choose any.** The statement now reads "There are no conflicts to declare."

- [x] No free credits, early access or other ties with any tool maker (keep as is) (Sterling, issue #239: "No conflicts to list")
- [ ] We had free credits or early access from (tool and terms in Notes): Edison Scientific / Zoo / CADSmith / GitHub / Anthropic

**Notes:**

### 15. Preprint

**Choose one.** The manuscript PDFs are already public in the repository, which the
cover letter discloses.

- [ ] Post on arXiv before the journal submission (Sterling, PR #97, 28 Nov 2026; bundle
  and metadata in [`../arxiv/`](../arxiv/); licence CC BY 4.0). **Withdrawn:** the submission
  was on hold and never posted; Sterling asked arXiv to withdraw it on 29 Dec 2026, Utah time
  (MOD-124630).
- [x] Post on ChemRxiv (Sterling, PR #240, 30 Dec 2026), without waiting for arXiv to confirm
  the withdrawal; files and form fields in [`../chemrxiv/`](../chemrxiv/)
- [ ] No preprint

### 16. Cover letter

The draft is [`paper/cover_letter/cover_letter.tex`](../cover_letter/cover_letter.tex)
([PDF](../cover_letter/cover_letter.pdf)), modelled on your signed letter in
`sgbaird/interp5DOF-paper` (`tensegrity-optimization` has only grant cover pages). It
includes the AI-use declaration that RSC requires in the letter, discloses that the
drafts are public in the repository, and names both co-corresponding authors. The
signatures, Zenodo DOI and preprint status are marked `[TODO]` in red.

**Addressee. Choose one.** Prof. Aspuru-Guzik directs the Acceleration Consortium,
now your second affiliation. The DD guidelines suggest addressing "the relevant
Associate Editor or Executive Editor". An optional sentence asking for a handling
editor without ties to the Consortium is in the `.tex` comments.

- [x] Prof. Alán Aspuru-Guzik, Editor-in-Chief (current)
- [ ] Dr Anna Rulka, Executive Editor
- [ ] An Associate Editor (name in Notes)

**Signed by. Choose any.**

- [x] Sam Charles
- [x] Sterling G. Baird

**Referees.** DD says not to list them in the letter, so they go in the submission
system. The scouted list is in
[`17-suggested-reviewers.md`](../mock_review/inputs/17-suggested-reviewers.md).
Milad Abolhasani and Joshua Schrier are DD Associate Editors, and Keith A. Brown and
Schrier have co-authored with you, so check those for conflicts. Names (4–6) in Notes:

**Notes:** The six suggested referees are in [`DD-SUBMISSION.md`](DD-SUBMISSION.md), section 4.
Sterling (30 Dec 2026): leave them there, although the file is public.

---

## C. Can wait until revision

### 17. Figure text and resolution

**Choose one.** The smallest printed text in Figs. 3–5 is 4.4–5.4 pt (aim for at
least 6–7 pt), and Figs. 1, 2 and 6 are scaled up so their photos fall below 600 dpi.

- [ ] Redraw the figures at final size now
- [ ] At revision

### 18. Table-of-contents graphic (8 × 4 cm, due at revision)

**Choose one.**

- [ ] The versatility figure from PR #173, cropped to 8 × 4 cm
- [ ] The Fig. 1a render
- [ ] Decide at revision

---

## D. Other

### 19. Tilt wording

**Choose one.** The paper now calls 45° "the steepest tilt used in this work" and adds:
"The servos can turn further, but steeper tilts were not tested." The firmware allows
0–180° at the servo, which the 2:1 gear makes 0–90° at the tube, but nobody has checked
that the hinge clears beyond 45°.

- [x] Keep (current)
- [ ] State the measured mechanical limit (angle in Notes)
- [ ] Drop the sentence about the servos

**Notes:**

### 20. Browser stack on the Pi

**Choose one.** Chromium, Xvfb, xdotool, Selenium and Playwright are installed on the
Pi and use no memory unless a browser is running
([docs](../../docs/pi-browser-automation.md)).

- [x] Keep installed (current)
- [ ] Remove it
