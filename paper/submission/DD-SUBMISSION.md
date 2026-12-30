# Digital Discovery submission: what to paste where

Prepared 29 Dec 2026 for issue #239 (PR #240), and updated on 30 Dec after the v1.0.0 release
(PR #242). **Nothing has been submitted.** Submit at
<https://mc.manuscriptcentral.com/dd> (RSC's ScholarOne). ScholarOne's exact prompts may differ
from the headings below. The content is what matters, and each field says where it comes from.

The statements in the paper and cover letter about the repository and the Zenodo release were
checked against `main` and the `v1.0.0` tag on 30 Dec 2026, after the release (version DOI
[10.5281/zenodo.25778515](https://doi.org/10.5281/zenodo.25778515); PR #242), and they hold. The
checks are listed under "Before posting" in
[`../chemrxiv/CHEMRXIV-SUBMISSION.md`](../chemrxiv/CHEMRXIV-SUBMISSION.md). The paper and cover
letter say that the prompts and replies of the Claude Code sessions are printed, with the design
discussion on GitHub, in Part 2 of the SI, and that the complete logs are on Zenodo. SI Part 2 is
therefore in the upload ZIP as a second ESI file (section 2). The session-log ZIP is no longer a
supplementary file (Sterling, 30 Dec 2026, PR #242); it stays on Zenodo, which the paper cites.

**Preprint.** The arXiv submission was on hold and was never posted. Sterling asked arXiv to
withdraw it on 29 December 2026, Utah time (request MOD-124630), and decided on 30 Dec to post
the paper on ChemRxiv without waiting for arXiv to confirm the withdrawal
([`../chemrxiv/CHEMRXIV-SUBMISSION.md`](../chemrxiv/CHEMRXIV-SUBMISSION.md)). The cover letter
says the authors plan to post a preprint on ChemRxiv; change it if the preprint is posted first
(section 5).

## 1. Type, title, abstract

| Field | Paste |
|---|---|
| Journal | Digital Discovery |
| Manuscript type | Full paper |
| Themed collection | None (regular Full paper) |
| Title | `An open-source powder doser for autonomous alloy discovery, designed by engineers and modelled by AI agents` |
| Keywords (if asked) | powder dosing; open-source hardware; self-driving laboratories; laser powder bed fusion; alloy discovery; AI-assisted design; generative CAD |

**Abstract** (245 words, 1,588 characters; RSC asks for about 50 to 250 words; the same text
as `main.tex`, with TeX removed):

```
Additive manufacturing of aerospace alloys depends on rapid, reproducible exploration of powder feedstocks, yet metering and blending dry metal powders remains largely manual in research laboratories. Commercial dispensers are costly and closed to modification, and we found no open-source powder doser tested on feedstocks for laser powder bed fusion (L-PBF). We developed an open-source, low-cost, modular powder doser for a self-driving materials-discovery loop in which dosed powders feed ultrasonic atomization and L-PBF. The first module, a single channel built from 3D-printed parts and off-the-shelf electronics, cost under $200 plus an analytical balance, whereas commercial dosing systems cost tens of thousands of dollars. In closed loop, every 1 g dose on seven of 13 tested powders landed within ±5% of the target; smaller doses were less reliable. With a revised procedure that steps the tilt down as the cup fills, all 20 completed 2 g doses of AlSi10Mg landed within ±5%, 11 of them within ±1 mg. The doser also ran in a glove box under an AI agent's control, and filled atomizer charges with AlSi10Mg and with Al 4047 from our own atomizer. Its parts were designed by engineers and, from April to July 2026, modelled by AI agents (GitHub Copilot, mostly with Claude Opus 4.7–4.8; Zoo Design Studio's Zookeeper): engineers supplied dimensions, sketches, and manufacturing constraints; AI modelled the parts as editable parametric scripts; and engineers reviewed, printed, and iterated. AI was most effective as a modelling assistant rather than an autonomous design agent.
```

## 2. Files

Upload [`dd-upload/powder-doser-DD-upload.zip`](dd-upload/powder-doser-DD-upload.zip) in one
transaction (RSC: "a ZIP file containing up to 20 files"; this one has 15). After ScholarOne
unpacks it, set each file's designation as listed in [`dd-upload/FILES.md`](dd-upload/FILES.md):
`manuscript.pdf` is the main document, `supplementary-information.pdf` and
`supplementary-information-part2.pdf` are the ESI, and `cover-letter.pdf` the cover letter.
`manuscript.tex`, `manuscript.bbl`, `fig1.pdf` to `fig8.pdf` and `rsc-template-graphics.pdf` are
the native LaTeX files RSC asks LaTeX users to supply with the PDF. Rebuild the ZIP after any
change to the paper: `python3 paper/submission/make_dd_upload.py`.

**SI Part 2** (`supplementary-information-part2.pdf`, a copy of
[`../si_part2.pdf`](../si_part2.pdf); its size and page count are in
[`dd-upload/FILES.md`](dd-upload/FILES.md)) is "Supplementary Information, Part 2: design
discussion and AI sessions". It prints every issue, pull request and discussion of the
repository through 28 December 2026, every post in full, and, under the comment that started each
one, the replies of the 496 Claude Code sessions whose logs are on Zenodo. It is a separate file
so that the main SI (32 pages) stays usable. RSC asks for "log files that include the inputs and
outputs" of LLMs: Part 2 prints the inputs (the comments that started the sessions) and the
outputs (every reply), and the Zenodo record
([10.5281/zenodo.25776443](https://doi.org/10.5281/zenodo.25776443), CC BY 4.0) holds the
complete logs, with the tool calls. It is built by
[`../si_part2/build_si_part2.py`](../si_part2/build_si_part2.py), which says how to rebuild it;
the paper says the logs are <!-- session-logs -->archived on Zenodo, with their tool calls, at <https://doi.org/10.5281/zenodo.25776443>, and their prompts and replies are printed in Part 2 of the SI, with the discussion in the repository's issue, pull-request and discussion threads<!-- /session-logs -->.

- **Posts by other people.** Part 2's title page and reading guide say: "Posts by people other than the authors are reproduced from the public repository. They remain their authors' own and are not covered by this article's license." The
  repository's README says the same under "Licenses", and SI Section S15 too. Nothing in the
  paper, the SI or this guide says otherwise: the paper's licences cover the repository's files,
  and the README names this exception (checked 30 Dec 2026, PR #242).
- **Left out of Part 2,** each marked in place: three passages that looked up private
  individuals, and judgments of whether a named person earned authorship, with the agents'
  reviews of people's contributions made for that purpose (Sterling, 30 Dec 2026, PR #242).
- **File size: not checked.** Nobody has checked ScholarOne's or *Digital Discovery*'s limit on
  the size of a file or a submission. SI Part 2 is 21.3 MB (1,580 pages) and makes the ZIP
  61.7 MB. If ScholarOne refuses the ZIP, upload `supplementary-information-part2.pdf` on its own
  as ESI, or ask the editorial office.
- **Not uploaded:** `powder-doser-ai-session-logs.zip`. It was planned as a supplementary file
  until 30 Dec 2026; the paper no longer says it is supplied with the article.

## 3. Authors

In this order. Sam and Sterling are co-corresponding authors (marked on the first page and
stated in the cover letter, as RSC asks).

| # | Name | E-mail | Institution(s), in order | ORCID | Corresponding |
|---|---|---|---|---|---|
| 1 | Sam Charles | samuelwcharles@gmail.com | Department of Mechanical Engineering, Brigham Young University, Provo, UT, USA | Ask Sam | Yes |
| 2 | Will Mulberry | Ask Will | Department of Mechanical Engineering, Brigham Young University, Provo, UT, USA | Ask Will | No |
| 3 | Luke Winters | Ask Luke | Department of Mechanical Engineering, Brigham Young University, Provo, UT, USA | Ask Luke | No |
| 4 | Sterling G. Baird | sterling.baird@byu.edu | 1. Acceleration Consortium, University of Toronto, 80 St George St, Toronto, ON M5S 3H6, Canada; 2. Department of Mechanical Engineering, Brigham Young University, Provo, UT, USA | 0000-0002-4491-6876 | Yes |

RSC requires an ORCID iD from the submitting author at revision.

## 4. Suggested referees

Enter these in ScholarOne only. RSC's guidelines say they go in the submission system, not
the cover letter. Checked on 29 Dec 2026: none is on *Digital Discovery*'s editorial or
advisory board, none has a paper with Sterling since 2021 (OpenAlex), and none is at BYU or the
University of Toronto. Each e-mail address is on the institutional page linked.

| # | Name | Institution | E-mail | Institutional page | Why them | Example paper |
|---|---|---|---|---|---|---|
| 1 | Johannes G. Khinast | Graz University of Technology, Austria | khinast@tugraz.at | [TU Graz IPPT team](https://www.tugraz.at/en/institutes/ippt/institute/team) | Powder feeding and dosing in pharmaceutical manufacturing | [10.1208/s12249-020-01835-5](https://doi.org/10.1208/s12249-020-01835-5) |
| 2 | Thomas De Beer | Ghent University, Belgium | Thomas.DeBeer@UGent.be | [UGent PAT lab](https://www.ugent.be/fw/pharmaceutical-analysis/en/research/pat/team/thomasdebeer.htm) | Continuous manufacturing and powder feeders | [10.1016/j.ijpharm.2018.12.066](https://doi.org/10.1016/j.ijpharm.2018.12.066) |
| 3 | Dan J. Thoma | University of Wisconsin-Madison, USA | dthoma@wisc.edu | [Thoma group](https://thoma.msae.wisc.edu/people/) | High-throughput alloy discovery by additive manufacturing | [10.1016/j.cossms.2024.101188](https://doi.org/10.1016/j.cossms.2024.101188) |
| 4 | Iain Todd | University of Sheffield, UK | iain.todd@sheffield.ac.uk | [Sheffield profile](https://sheffield.ac.uk/cmbe/people/cbe-academic-staff/iain-todd) | Alloy design for additive manufacturing, blended powders | [10.1080/17452759.2019.1584402](https://doi.org/10.1080/17452759.2019.1584402) |
| 5 | Joshua M. Pearce | Western University, Canada | joshua.pearce@uwo.ca | [Western Engineering profile](https://www.eng.uwo.ca/electrical/faculty/pearce_j/index.html) | Open-source scientific hardware and its economics | [10.1016/j.ohx.2020.e00139](https://doi.org/10.1016/j.ohx.2020.e00139) |
| 6 | Faez Ahmed | Massachusetts Institute of Technology, USA | faez@mit.edu | [MIT profile](https://sqi.mit.edu/about/people/faez-ahmed) | AI for engineering design and generative CAD | [10.1115/1.4071305](https://doi.org/10.1115/1.4071305) |

Substitutes: Fernando J. Muzzio, Rutgers University, muzzio@rutgers.edu
([page](https://cbe.rutgers.edu/people/fernando-muzzio)), powder mixing and feeding; Richard W.
Bowman, University of Glasgow, Richard.Bowman@glasgow.ac.uk
([page](https://www.gla.ac.uk/schools/physics/staff/richardbowman)), open-source laboratory
hardware (OpenFlexure).

Notes: Thoma has published with Jason Hattrick-Simpers (University of Toronto), an indirect
link only. The paper cites Pearce's work, which is not a conflict. Left out: everyone on the
*Digital Discovery* editorial and advisory boards, and Sterling's co-authors since 2021.
Opposed referees: none. This file is public; Sterling decided on 30 Dec 2026 to leave this
table here.

## 5. Statements

| Field | Paste |
|---|---|
| Funding | `This research received no specific grant from any funding agency in the public, commercial, or not-for-profit sectors.` (FundRef: no funder) |
| Conflicts of interest | `There are no conflicts to declare.` |
| Data availability | The "Data availability" section of `main.tex`, as printed in `manuscript.pdf` |
| Preprint | `We plan to post a preprint of this manuscript on ChemRxiv.` (the cover letter's wording). If it is posted before you submit, give its DOI instead, in the cover letter too. There is no arXiv preprint to declare: the arXiv submission was on hold, never posted, and its withdrawal was requested on 29 Dec 2026 (MOD-124630). |
| Previously submitted to an RSC journal | No |
| Generative AI | Declared in the cover letter, the Experimental section and the Acknowledgements (tools, models and dates). The Claude Code session logs are <!-- session-logs -->archived on Zenodo, with their tool calls, at <https://doi.org/10.5281/zenodo.25776443>, and their prompts and replies are printed in Part 2 of the SI, with the discussion in the repository's issue, pull-request and discussion threads<!-- /session-logs --> |
| Licences | Hardware CERN-OHL-P-2.0, code MIT, data and documentation CC BY 4.0 (README's "Licenses" table). Posts by people other than the authors, reproduced in SI Part 2, remain their authors' own and are not covered (Part 2's title page and guide, SI Section S15, and the README) |
| Open access | Settled (Sterling, issue #239); nothing to check here |
| Cover letter | `cover-letter.pdf` in the ZIP, addressed to the Executive Editor, Anna Rulka |

## 6. Later, at revision

- **Table of contents entry** (RSC: required at revision): a graphic at most 8 cm wide and 4 cm
  high (TIFF, 600 dpi or more) and one or two sentences of at most 250 characters. A draft:
  `A 3D-printed powder doser that costs under $200 plus a balance doses metal and food powders in closed loop; AI agents modelled its parts from engineers' drawings.`
- Figures as TIFF at 600 dpi or more (RSC converts the PDFs otherwise).
- The submitting author's ORCID iD.
