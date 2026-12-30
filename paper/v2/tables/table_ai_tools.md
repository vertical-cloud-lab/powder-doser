| Tool | What it did here | When | Models |
|---|---|---|---|
| GitHub Copilot coding agent | Modelled the AI-made parts as CadQuery or OpenSCAD code, one pull request per part; rendered views and ran solid and interference checks | 23 Apr – 30 Jun 2026 (CAD) | Claude Opus 4.7, then Opus 4.8; a few requests on Haiku 4.5, Sonnet 4.6, and Fable 5 |
| Claude, local session | First Archimedes auger (OpenSCAD) at the hackathon; the commit trailers name the model, not the tool | 23–24 Apr 2026 | Claude Sonnet 4.6 |
| CADSmith (multi-agent text-to-CadQuery), run by the coding agent | Mounting plate and baseplate; whole doser from per-part prompts that the coding agent wrote from the issue #104 request | May – Jun 2026 | Claude Sonnet 4.5; Opus 4.5 |
| Zoo Text-to-CAD API | KCL parts from text; whole doser from 11 per-part prompts that the coding agent wrote from the issue #104 request | May – Jun 2026 | Zoo 'kcl' model |
| Zoo Design Studio, Zookeeper agent | Conversational modelling in a live CAD view: the tap collar (three iterations), a servo pinion, multi-doser parts | May – Jul 2026 | Zookeeper (model not recorded) |
| Claude Code, GitHub Actions | Ran the test campaign on the rig, firmware, data analysis, figures; assembled the team's parts through the Onshape API (Oct) | 30 Jun – Dec 2026 | Claude Opus 4.8, Fable 5, Opus 5, Opus 5.5, Fable 5.1 |
| Edison Scientific | Literature searches and analysis-mode reviews (including mock peer review) | Apr – Oct 2026 | job types only (PaperQA3) |
| Engineers, conventional CAD (not AI) | Recreated the parts that were tested (Fusion 360, #120); multi-doser (Onshape) | From 2 Jul 2026 | -- |
