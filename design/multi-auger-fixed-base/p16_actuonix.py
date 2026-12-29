"""Fetch Actuonix's own P16-200 CAD and regroup it into two solids, the housing and the rod (issue #204, 30 Nov).

Actuonix publishes STEP files for every P16 stroke on its product page (https://www.actuonix.com/p16-p,
"P16_STP.zip"). p16_200mm_in.stp is the P16-200 retracted: a Pro/ENGINEER assembly of 12 bodies.  Two of them
move when the rod runs out (SHAFT_10688_200MM and PLUG_10428, the rod and its rod end: 200 mm further out in
p16_200mm_out.stp); the other ten (clamshell halves, extension tube, guide, grommet, five screws) stay put.
This script fuses each group into one solid and moves it into the pin frame the Onshape assembly uses:

    origin on the rear pin's axis, midway through the 8 mm lug; +X along the pins; +Z along the rod, toward
    the rod end; Y = Z x X (the gearbox side of the housing is +Y).

In that frame the rod-end pin sits at (0, 0, 247.4) mm retracted: 247.4 mm hole to hole, closed.

    pip install cadquery
    python p16_actuonix.py            # writes actuator-assembly/p16_200_actuonix.step (not committed: Actuonix's CAD)
"""
from __future__ import annotations

import io
import sys
import urllib.request
import zipfile
from pathlib import Path

import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Ax3, gp_Dir, gp_Pnt, gp_Trsf
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label, TDF_LabelSequence
from OCP.TDocStd import TDocStd_Document
from OCP.TopLoc import TopLoc_Location
from OCP.TopTools import TopTools_ListOfShape
from OCP.XCAFDoc import XCAFDoc_DocumentTool

HERE = Path(__file__).resolve().parent
URL = "https://www.actuonix.com/assets/images/datasheets/P16_STP.zip"
MEMBER = "p16_200mm_in.stp"
HOUSING = ("CLAM_P16_BOT", "CLAM_P16_TOP", "EXTENSION", "GUIDE", "GROMMET", "FASTENER")
ROD = ("SHAFT", "PLUG")
REAR_PIN_STEP = (-10.5, 0.0, -4.5)       # the rear lug's hole axis (along STEP +y) meets the rod axis (STEP +z) here
CLOSED = 247.4                           # rod-end hole (STEP z 242.9) to the rear hole, retracted


def load(fn):
    """[(product name, located shape)] for every leaf body of a STEP assembly."""
    doc = TDocStd_Document(TCollection_ExtendedString("doc"))
    r = STEPCAFControl_Reader()
    r.SetNameMode(True)
    r.ReadFile(str(fn))
    r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    free = TDF_LabelSequence()
    st.GetFreeShapes(free)
    out = []

    def walk(lab, loc):
        ref = lab
        if st.IsReference_s(lab):
            ref = TDF_Label()
            st.GetReferredShape_s(lab, ref)
        if st.IsAssembly_s(ref):
            comps = TDF_LabelSequence()
            st.GetComponents_s(ref, comps)
            for i in range(1, comps.Length() + 1):
                c = comps.Value(i)
                walk(c, loc.Multiplied(st.GetLocation_s(c)))
        else:
            nm = TDataStd_Name()
            name = nm.Get().ToExtString() if ref.FindAttribute(TDataStd_Name.GetID_s(), nm) else ""
            out.append((name, st.GetShape_s(ref).Moved(loc)))

    for i in range(1, free.Length() + 1):
        walk(free.Value(i), TopLoc_Location())
    return out


def fuse(shapes):
    a, t = TopTools_ListOfShape(), TopTools_ListOfShape()
    a.Append(shapes[0])
    for s in shapes[1:]:
        t.Append(s)
    f = BRepAlgoAPI_Fuse()
    f.SetArguments(a)
    f.SetTools(t)
    f.SetFuzzyValue(1e-4)
    f.Build()
    u = ShapeUpgrade_UnifySameDomain(f.Shape(), True, True, True)
    u.Build()
    return u.Shape()


def regroup(step_path):
    T = gp_Trsf()
    T.SetTransformation(gp_Ax3(gp_Pnt(*REAR_PIN_STEP), gp_Dir(0, 0, 1), gp_Dir(0, 1, 0)))
    parts = load(step_path)
    mv = lambda s: cq.Shape.cast(BRepBuilderAPI_Transform(s, T, True).Shape())  # noqa: E731
    return (mv(fuse([s for n, s in parts if n.startswith(HOUSING)])),
            mv(fuse([s for n, s in parts if n.startswith(ROD)])))


def main(out=HERE / "actuator-assembly" / "p16_200_actuonix.step"):
    tmp = Path("/tmp/p16_actuonix")
    tmp.mkdir(exist_ok=True)
    raw = tmp / MEMBER
    if not raw.exists():
        req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as r:
            zipfile.ZipFile(io.BytesIO(r.read())).extract(MEMBER, tmp)
    housing, rod = regroup(raw)
    asm = cq.Assembly(name="P16-200 (Actuonix)")
    asm.add(housing, name="P16-200 housing", color=cq.Color(0.22, 0.23, 0.25))
    asm.add(rod, name="P16-200 rod", color=cq.Color(0.80, 0.81, 0.84))
    out.parent.mkdir(exist_ok=True)
    asm.export(str(out))
    print(f"housing {housing.Volume() / 1000:.2f} cm3, rod {rod.Volume() / 1000:.2f} cm3 -> {out}")


if __name__ == "__main__":
    main(*(Path(a) for a in sys.argv[1:]))
