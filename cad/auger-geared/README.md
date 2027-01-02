# Geared auger STL from pull request #49

`archimedes-auger-geared.stl` is a byte-identical copy of the file at the same path on the
branch of pull request #49, which was never merged. It is here so that
`paper/figures/data/build_auger_comparison.py` (SI Table S7, "augercompare") runs without
that branch.

| | |
|---|---|
| Branch | `copilot/add-new-auger-design` |
| Commit | `926879a` (15 May 2026), the last commit that changed the file; unchanged at the branch head `6961d92` |
| Original path | `cad/auger-geared/archimedes-auger-geared.stl` |
| Git blob | `fd5e3f5dbea4a40433e202167be000d8a494ea38` |

The script measures the flight's hand and the open volume of the AI-modelled auger on this
mesh, and checks on it the blade thickness it works out from the OpenSCAD parameters. The
OpenSCAD source the STL was exported from is in
[`../ai-modeled/auger-geared/`](../ai-modeled/auger-geared/) (see
[`../ai-modeled/README.md`](../ai-modeled/README.md)).

To check the copy: `git hash-object archimedes-auger-geared.stl` prints the blob above.
