"""Add the P16-200 actuators, their U-brackets and pins to Ethan's tri-star assembly in Onshape (issue #204, 30 Nov).

Ethan's document "Mounting plate-linear actuator" holds the tri-star (base, three gearless modules with the L4
clevis block, three leg units) in the assembly tab "Assemby-Claude edits".  This script, run against that tab:

  1. imports Actuonix's own P16-200 STEP (P16_STP.zip from actuonix.com, p16_200mm_in.stp, retracted) as a
     Part Studio with two parts, the housing and the rod, regrouped by p16_actuonix.py into the pin frame
     (origin on the rear pin, +X along the pins, +Z along the rod), so the rod can slide in the housing;
  2. builds the U-bracket that ships with the P16 as a native Part Studio (Actuonix publishes no CAD for it);
  3. imports the pins, nuts and the bracket screw (actuator_hardware.py) as a third Part Studio;
  4. adds mate connectors to those three Part Studios, and two assembly mate connectors on Ethan's parts
     (the clevis block's pin axis, midway between its lugs; the floor of the leg head's bracket pocket);
  5. inserts one set into module 1 and mates it: bracket fastened in the pocket, housing revolute on the
     bracket's pin, rod slider in the housing (0-200 mm), rod end revolute on the clevis pin, every screw and
     nut fastened on its pin;
  6. adds the new instances to Ethan's "Circular pattern 2", so modules 2 and 3 get the same set.

Every step records what it made in actuator-assembly/onshape.json, so a rerun resumes where it stopped.

    pip install requests numpy cadquery
    python onshape_actuators.py              # needs ONSHAPE_ACCESS_KEY / ONSHAPE_SECRET_KEY (Ethan's key)
    python onshape_actuators.py --readback   # only re-read the assembly (definition, about 2 calls)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import onshape_clevis as OC                     # noqa: E402  (REST helpers and the Sketch class)
from onshape_clevis import boolean, call, enum, extrude, qty, Sketch  # noqa: E402

OUT = HERE / "actuator-assembly"
STATE_P = OUT / "onshape.json"
DID, WID = "1f033c26f75115eeb9473763", "f0fa8221606a7f39e935b1b3"
ASM = "5ed1dab79c1b9c5a9089b3d0"                # tab "Assemby-Claude edits"
CLEVIS_OCC = "MPo/PdTjl8922B2f2"                 # Clevis block <1>: module 1, a seed of "Circular pattern 2"
LEGHEAD_OCC = "IetE80i2M954mXDk4"                # Leg head <2>: the leg under module 1
LEGHEAD_QPATH = ["MCCG7mg5XwfaLn3NV", LEGHEAD_OCC]  # ...a pattern instance: queries need the pattern's node first
LUG_HALF = 5.25                                  # a lug's mid-plane to the clevis block's mid-plane (4 mm lugs, 6.5 gap)
CLEVIS_PIN_FACES = ("JSS", "JSW")                # the pin hole in each lug of the clevis block
CLEVIS_PIN_LOCAL = (0.0, -2.0, -9.75)            # its centre, clevis block frame (mm)
POCKET_FLOOR = "JiK"                             # the floor of the bracket pocket in the leg head's tab
POCKET_LOCAL = (0.0, 258.5, -239.1)              # its centre, leg frame (mm)
PATTERN = "Circular pattern 2"
CLOSED = 247.4                                   # hole to hole, retracted, measured in Actuonix's STEP
STROKE = 200.0
UB = json.loads((HERE / "l4_details.json").read_text())["bracket"]["u_bracket"]
HW = None                                        # actuator_hardware.parts(), loaded when needed

ORIGIN_Q = 'query=qCreatedBy(makeId("Origin"), EntityType.VERTEX);'


# --------------------------------------------------------------------------- #
# state
# --------------------------------------------------------------------------- #
def load_state():
    return json.loads(STATE_P.read_text()) if STATE_P.exists() else {}


def save_state(s):
    s["api_calls_total"] = s.get("api_calls_before_this_run", 0) + OC.CALLS["n"]
    STATE_P.write_text(json.dumps(s, indent=1) + "\n")


# --------------------------------------------------------------------------- #
# import a STEP file as a Part Studio
# --------------------------------------------------------------------------- #
def import_step(path: Path, tab_name: str):
    import requests
    with open(path, "rb") as fh:
        OC.CALLS["n"] += 1
        r = requests.post(f"{OC.API}/blobelements/d/{DID}/w/{WID}", auth=OC._auth(), timeout=600,
                          headers={"Accept": "application/json"},
                          files={"file": (f"{tab_name}.step", fh, "application/octet-stream")},
                          data={"formatName": "STEP", "flattenAssemblies": "true", "yAxisIsUp": "false",
                                "storeInDocument": "false", "translate": "true", "createComposite": "false",
                                "allowFaultyParts": "false", "importAppearances": "true", "notifyUser": "false",
                                "encodedFilename": f"{tab_name}.step"})
    if not r.ok:
        raise RuntimeError(f"upload {path.name} -> HTTP {r.status_code}: {r.text[:600]}")
    info = r.json()
    tid = info.get("translationId")
    if not tid:
        raise RuntimeError(f"upload {path.name}: no translation id in {str(info)[:400]}")
    for _ in range(60):
        time.sleep(5)
        st = call("GET", f"/translations/{tid}")
        if st.get("requestState") == "DONE":
            if not st.get("resultElementIds"):
                raise RuntimeError(f"translation of {path.name} made no tab: {str(st)[:400]}")
            return st["resultElementIds"][0], tid
        if st.get("requestState") == "FAILED":
            raise RuntimeError(f"translation of {path.name} failed: {st.get('failureReason')}")
    raise RuntimeError(f"translation of {path.name} did not finish")


def parts_of(eid):
    return call("GET", f"/parts/d/{DID}/w/{WID}/e/{eid}")


def add_feature(eid, feat):
    res = call("POST", f"/partstudios/d/{DID}/w/{WID}/e/{eid}/features", {"feature": feat})
    st = res.get("featureState", {}).get("featureStatus", "?")
    print(f"  {feat['name']:<28} {feat['featureType']:<14} {res['feature']['featureId']}  {st}", flush=True)
    if st != "OK":
        raise RuntimeError(f"feature {feat['name']} came back {st}")
    return res["feature"]["featureId"]


# --------------------------------------------------------------------------- #
# mate connectors in a Part Studio: on the origin, moved and turned, owned by one part
# --------------------------------------------------------------------------- #
def ps_mc(name, t=(0.0, 0.0, 0.0), rot_axis="ABOUT_Z", rot_deg=0.0, owner_part_id=None):
    p = [enum("OriginCreationType", "ON_ENTITY", "originType"),
         {"btType": "BTMParameterQueryList-148", "parameterId": "originQuery",
          "queries": [{"btType": "BTMIndividualQuery-138", "queryString": ORIGIN_Q}]},
         enum("EntityInferenceType", "POINT", "entityInferenceType"),
         boolean(True, "transform"),
         qty(f"{t[0]:g} mm", "translationX"), qty(f"{t[1]:g} mm", "translationY"), qty(f"{t[2]:g} mm", "translationZ"),
         enum("RotationType", rot_axis, "rotationType"), qty(f"{rot_deg:g} deg", "rotation")]
    if owner_part_id:
        p.append({"btType": "BTMParameterQueryList-148", "parameterId": "ownerPart",
                  "queries": [{"btType": "BTMIndividualQuery-138", "deterministicIds": [owner_part_id]}]})
    return {"btType": "BTMFeature-134", "featureType": "mateConnector", "name": name, "parameters": p}


# --------------------------------------------------------------------------- #
# the U-bracket, native
# --------------------------------------------------------------------------- #
def bracket_plan(owner=None):
    o, i, w, h, t, hole = UB["outside"], UB["inside"], UB["width"], UB["pin_above_base"], UB["sheet"], UB["hole"]

    def side():                                   # Right plane: u = Y, v = Z; the cheek outline seen along the pin
        s = Sketch()
        a, b, c = (-w / 2, -h), (w / 2, -h), (w / 2, 0.0)
        bot = s.line(a, b)
        rgt = s.line(b, c)
        arc = s.arc((0.0, 0.0), w / 2, (1.0, 0.0), math.pi)
        lft = s.line((-w / 2, 0.0), a)
        s.coincident(f"{bot}.end", f"{rgt}.start")
        s.coincident(f"{rgt}.end", f"{arc}.start")
        s.coincident(f"{arc}.end", f"{lft}.start")
        s.coincident(f"{lft}.end", f"{bot}.start")
        s.con("TANGENT", OC.sv(rgt, "localFirst"), OC.sv(arc, "localSecond"))
        s.con("TANGENT", OC.sv(lft, "localFirst"), OC.sv(arc, "localSecond"))
        s.length(bot, w)
        s.length(rgt, h)
        return s

    def gap():
        s = Sketch()
        ids = s.polygon([(-w / 2 - 1, -h + t), (w / 2 + 1, -h + t), (w / 2 + 1, w), (-w / 2 - 1, w)])
        s.length(ids[1], h - t + w)
        return s

    def circ(d):
        s = Sketch()
        s.circle((0.0, 0.0), d)
        return s

    rq, tq = OC.plane_query("Right"), OC.plane_query("Top")
    return [
        ("Side sketch", lambda ids: side().feature("Side sketch", rq)),
        ("Bracket", lambda ids: extrude("Bracket", ids["Side sketch"], "NEW", o, symmetric=True)),
        ("Gap sketch", lambda ids: gap().feature("Gap sketch", rq)),
        ("Gap", lambda ids: extrude("Gap", ids["Gap sketch"], "REMOVE", i, symmetric=True)),
        ("Pin hole sketch", lambda ids: circ(hole).feature("Pin hole sketch", rq)),
        ("Pin holes", lambda ids: extrude("Pin holes", ids["Pin hole sketch"], "REMOVE", 20.0, symmetric=True)),
        ("Base hole sketch", lambda ids: circ(UB["base_hole"]).feature("Base hole sketch", tq)),
        ("Base hole", lambda ids: extrude("Base hole", ids["Base hole sketch"], "REMOVE", h + 3.0, opposite=True)),
        ("MC pin", lambda ids: ps_mc("Pin (Z along the pin)", rot_axis="ABOUT_Y", rot_deg=90.0, owner_part_id=owner)),
        ("MC base", lambda ids: ps_mc("Base underside (Z up)", t=(0.0, 0.0, -h), owner_part_id=owner)),
    ]


def build_bracket(S):
    b = S.setdefault("bracket", {})
    if "eid" not in b:
        b["eid"] = call("POST", f"/partstudios/d/{DID}/w/{WID}", {"name": "P16 U-bracket"})["id"]
        save_state(S)
    ids = b.setdefault("features", {})
    for label, fn in bracket_plan():
        if label.startswith("MC"):
            break
        if label not in ids:
            ids[label] = add_feature(b["eid"], fn(ids))
            save_state(S)
    if "part_id" not in b:
        pid = parts_of(b["eid"])[0]["partId"]
        call("POST", f"/metadata/d/{DID}/w/{WID}/e/{b['eid']}/p/{pid}",
             {"properties": [{"propertyId": OC.NAME_PROP, "value": "P16 U-bracket"}]})
        b["part_id"] = pid
        save_state(S)
    for label, fn in bracket_plan(b["part_id"]):
        if not label.startswith("MC") or label in ids:
            continue
        feat = fn(ids)
        if label in b.get("errored", {}):           # a connector that came back in error on an earlier run: fix it in place
            fid = b["errored"].pop(label)
            res = call("POST", f"/partstudios/d/{DID}/w/{WID}/e/{b['eid']}/features/featureid/{fid}",
                       {"feature": dict(feat, featureId=fid)})
            st = res.get("featureState", {}).get("featureStatus", "?")
            print(f"  {feat['name']:<28} {feat['featureType']:<14} {fid}  {st} (updated)", flush=True)
            if st != "OK":
                raise RuntimeError(f"feature {feat['name']} came back {st}")
            ids[label] = fid
        else:
            ids[label] = add_feature(b["eid"], feat)
        save_state(S)


# --------------------------------------------------------------------------- #
# the two imports
# --------------------------------------------------------------------------- #
def build_import(S, key, path, tab, mcs):
    """mcs: list of (label, part name, kwargs for ps_mc)."""
    d = S.setdefault(key, {})
    if "eid" not in d:
        d["eid"], d["translation"] = import_step(path, tab)
        save_state(S)
        print(f"  imported {path.name} -> element {d['eid']}", flush=True)
    if "parts" not in d:
        d["parts"] = {p["name"]: p["partId"] for p in parts_of(d["eid"])}
        save_state(S)
        print("  parts:", d["parts"], flush=True)
    ids = d.setdefault("mcs", {})
    for label, part_name, kw in mcs:
        if label not in ids:
            ids[label] = add_feature(d["eid"], ps_mc(label, owner_part_id=d["parts"][part_name], **kw))
            save_state(S)


def actuator_mcs():
    return [("Rear pin", "P16-200 housing", dict(rot_axis="ABOUT_Y", rot_deg=90.0)),
            ("Rod axis (housing)", "P16-200 housing", {}),
            ("Rod axis (rod)", "P16-200 rod", {}),
            ("Rod pin", "P16-200 rod", dict(t=(0.0, 0.0, CLOSED), rot_axis="ABOUT_Y", rot_deg=90.0))]


def hardware_mcs(only=None, skip=()):
    import actuator_hardware as AH
    return [(f"{name} ({frame})", name, dict(t=(k * AH.SPACING, 0.0, 0.0)))
            for k, (name, _w, _c, frame) in enumerate(AH.parts())
            if (only is None or name in only) and name not in skip]


SCREW_8_32 = "8-32 x 5-8 pan head screw"          # Onshape dropped it from the first hardware import; it has its own tab


# --------------------------------------------------------------------------- #
# the assembly
# --------------------------------------------------------------------------- #
def asm_path():
    return f"/assemblies/d/{DID}/w/{WID}/e/{ASM}"


def definition():
    return call("GET", asm_path(), params={"includeMateFeatures": "true", "includeMateConnectors": "true",
                                           "includeNonSolids": "false"})


def M(occ_transform):
    return np.array(occ_transform, float).reshape(4, 4)


def world(Tm, p_mm):
    return (Tm @ np.array([p_mm[0] / 1000.0, p_mm[1] / 1000.0, p_mm[2] / 1000.0, 1.0]))[:3] * 1000.0


def infq(occ, det_id, inference):
    return {"btType": "BTMInferenceQueryWithOccurrence-1083", "path": occ if isinstance(occ, list) else [occ],
            "deterministicIds": [det_id],
            "inferenceType": inference, "secondDeterministicId": "", "secondEntityQuery": "", "entityQuery": ""}


def asm_mc(name, origin_type, q1, q2=None, flip=False, rot_deg=0.0, tz=0.0):
    p = [enum("Origin type", origin_type, "originType"),
         {"btType": "BTMParameterQueryWithOccurrenceList-67", "parameterId": "originQuery", "queries": [q1]},
         {"btType": "BTMParameterQueryWithOccurrenceList-67", "parameterId": "originAdditionalQuery",
          "queries": [q2] if q2 else []},
         boolean(flip, "flipPrimary"),
         boolean(bool(rot_deg) or bool(tz), "transform"),
         qty("0 mm", "translationX"), qty("0 mm", "translationY"), qty(f"{tz:g} mm", "translationZ"),
         enum("Rotation axis", "ABOUT_Z", "rotationType"), qty(f"{rot_deg:g} deg", "rotation")]
    return {"btType": "BTMMateConnector-66", "featureType": "mateConnector", "name": name, "parameters": p}


def clevis_mc(flip=False, tz=LUG_HALF):
    """On the mid-point of one lug's pin hole (BETWEEN_ENTITIES of the two holes landed 1 mm off centre), moved
    along the pin to the block's mid-plane, so the rod end sits midway between the lugs."""
    return asm_mc("Clevis pin, module 1 (between the lugs)", "ON_ENTITY",
                  infq(CLEVIS_OCC, CLEVIS_PIN_FACES[1], "MID_AXIS_POINT"), flip=flip, tz=tz)


def pocket_mc(rot_deg=0.0):
    return asm_mc("Bracket pocket, leg under module 1", "ON_ENTITY", infq(LEGHEAD_QPATH, POCKET_FLOOR, "CENTROID"),
                  rot_deg=rot_deg)


def update_asm_feature(fid, feat):
    from urllib.parse import quote
    res = call("POST", f"{asm_path()}/features/featureid/{quote(fid, safe='')}", {"feature": dict(feat, featureId=fid)})
    st = res.get("featureState", {}).get("featureStatus", "?")
    print(f"  {feat['name']:<34} {feat['featureType']:<14} {fid}  {st} (updated)", flush=True)
    return st


def fq(feature_id, occ=None):
    return {"btType": "BTMFeatureQueryWithOccurrence-157", "featureId": feature_id,
            "path": [occ] if occ else [], "queryData": ""}


def mate(name, mtype, q1, q2, limits=None, flip=False):
    """Every parameter Onshape's own mates carry: without them a mate made through the API comes back in error."""
    lim = dict.fromkeys(("limitXMin", "limitXMax", "limitYMin", "limitYMax", "limitZMin", "limitZMax",
                         "limitAxialXMin", "limitAxialXMax", "limitAxialYMin", "limitAxialYMax", "limitAxialZMin",
                         "limitAxialZMax", "limitEulerConeAngleMax"))
    lim.update(limits or {})
    p = [enum("Mate type", mtype, "mateType"),
         {"btType": "BTMParameterQueryWithOccurrenceList-67", "parameterId": "mateConnectorsQuery", "queries": [q1, q2]},
         boolean(False, "mateOffsetEnabled"),
         qty("0 mm", "mateOffsetDistanceX"), qty("0 mm", "mateOffsetDistanceY"), qty("0 mm", "mateOffsetDistanceZ"),
         enum("Rotation axis", "ABOUT_X", "rotationType"), qty("0 deg", "rotation"),
         boolean(bool(limits), "limitsEnabled")]
    for pid, expr in lim.items():
        unit = "deg" if "Axial" in pid or "Cone" in pid else "mm"
        p.append({"btType": "BTMParameterNullableQuantity-807", "parameterId": pid, "isNull": False,
                  "nullValue": "No maximum" if pid.endswith("Max") else "No minimum",
                  "expression": expr if expr else f"0 {unit}"})
    p += [boolean(False, "functionalconnection"),
          {"btType": "BTMParameterQueryWithOccurrenceList-67", "parameterId": "facestoconnect", "queries": []},
          boolean(not flip, "primaryAxisAlignment"),
          enum("Reorient secondary axis", "PLUS_X", "secondaryAxisAlignment")]
    return {"btType": "BTMMate-64", "featureType": "mate", "name": name, "parameters": p}


def add_asm_feature(feat):
    res = call("POST", f"{asm_path()}/features", {"feature": feat})
    st = res.get("featureState", {}).get("featureStatus", "?")
    print(f"  {feat['name']:<34} {feat['featureType']:<14} {res['feature']['featureId']}  {st}", flush=True)
    return res["feature"]["featureId"], st


def mc_cs(defn, fid):
    """(origin mm, x, z) of an assembly mate connector, in world coordinates."""
    ra = defn["rootAssembly"]
    occ = {o["path"][-1]: M(o["transform"]) for o in ra["occurrences"]}
    for f in ra.get("features", []):
        if f["id"] == fid:
            fd = f["featureData"]
            if "mateConnectorCS" not in fd:
                raise RuntimeError(f"mate connector {fd.get('name')} did not solve: {fd}")
            cs = fd["mateConnectorCS"]
            T = occ[fd["occurrence"][-1]]
            o = world(T, [v * 1000.0 for v in cs["origin"]])
            return o, T[:3, :3] @ np.array(cs["xAxis"]), T[:3, :3] @ np.array(cs["zAxis"])
    raise KeyError(fid)


def frames(defn):
    """World frames for module 1's housing and rod, from the leg head and the clevis block where they are now."""
    ra = defn["rootAssembly"]
    occ = {o["path"][0]: M(o["transform"]) for o in ra["occurrences"] if len(o["path"]) == 1}
    Tl, Tc = occ[LEGHEAD_OCC], occ[CLEVIS_OCC]
    rear = world(Tl, (POCKET_LOCAL[0], POCKET_LOCAL[1], POCKET_LOCAL[2] + UB["pin_above_base"]))
    clev = world(Tc, CLEVIS_PIN_LOCAL)
    xl = Tl[:3, :3] @ np.array([1.0, 0.0, 0.0])
    L = float(np.linalg.norm(clev - rear))
    z = (clev - rear) / L
    x = xl - (xl @ z) * z
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    H = np.eye(4)
    H[:3, 0], H[:3, 1], H[:3, 2], H[:3, 3] = x, y, z, rear / 1000.0
    R = H.copy()
    R[:3, 3] = (rear + z * (L - CLOSED)) / 1000.0
    return dict(rear=rear, clevis=clev, hole_to_hole=L, rod_out=L - CLOSED, x_leg=xl, H=H, R=R)


def set_transform(occ, T):
    call("POST", f"{asm_path()}/occurrencetransforms",
         {"occurrences": [{"path": [occ]}], "transform": [float(v) for v in T.reshape(-1)], "isRelative": False})


def build_assembly(S):
    A = S.setdefault("assembly", {})
    act, br, hw = S["actuator"], S["bracket"], S["hardware"]
    # -- 1. assembly mate connectors on Ethan's parts
    mcs = A.setdefault("mate_connectors", {})
    if "clevis pin" not in mcs:
        mcs["clevis pin"], _ = add_asm_feature(clevis_mc())
        save_state(S)
    if "bracket pocket" not in mcs:
        mcs["bracket pocket"], _ = add_asm_feature(pocket_mc())
        save_state(S)
    if not A.get("mc_defs_v2"):                 # the first run's definitions (BETWEEN_ENTITIES; no pattern node in the path)
        update_asm_feature(mcs["clevis pin"], clevis_mc())
        update_asm_feature(mcs["bracket pocket"], pocket_mc())
        A["mc_defs_v2"] = True
        save_state(S)
    # -- 2. check them: the clevis connector on the pin centre with Z along the leg's +x; the pocket's X along +x
    if not A.get("mc_checked"):
        for attempt in range(3):
            d = definition()
            fr = frames(d)
            o1, x1, z1 = mc_cs(d, mcs["clevis pin"])
            o2, x2, z2 = mc_cs(d, mcs["bracket pocket"])
            xl = fr["x_leg"]
            found = dict(clevis_origin=o1.round(3).tolist(), clevis_expected=fr["clevis"].round(3).tolist(),
                         clevis_z=z1.round(4).tolist(), pocket_origin=o2.round(3).tolist(),
                         pocket_expected=world(M(next(o["transform"] for o in d["rootAssembly"]["occurrences"]
                                                      if o["path"][-1] == LEGHEAD_OCC)), POCKET_LOCAL).round(3).tolist(),
                         pocket_x=x2.round(4).tolist(), pocket_z=z2.round(4).tolist(), x_leg=xl.round(4).tolist())
            print("  MCs:", found, flush=True)
            A.setdefault("mc_found", []).append(found)
            fix = False
            if float(np.linalg.norm(o1 - fr["clevis"])) > 0.05:      # moved the wrong way along the pin: go the other way
                A["clevis_tz"] = -A.get("clevis_tz", LUG_HALF)
                fix = True
            flip = A.get("clevis_flip", False)
            if float(z1 @ xl) < 0:
                flip = not flip
                fix = True
            A["clevis_flip"] = flip
            if fix:
                update_asm_feature(mcs["clevis pin"], clevis_mc(flip=flip, tz=A.get("clevis_tz", LUG_HALF)))
            ang = math.degrees(math.atan2(float(np.cross(x2, xl) @ z2), float(x2 @ xl)))
            if abs(ang) > 0.5:
                A["pocket_rot_deg"] = round(A.get("pocket_rot_deg", 0.0) + ang, 3)
                update_asm_feature(mcs["bracket pocket"], pocket_mc(A["pocket_rot_deg"]))
                fix = True
            save_state(S)
            if not fix:
                break
        A["mc_checked"] = True
        save_state(S)
    # -- 3. insert one set for module 1
    inst = A.setdefault("instances", {})
    want = [("housing", act["eid"], act["parts"]["P16-200 housing"]),
            ("rod", act["eid"], act["parts"]["P16-200 rod"]),
            ("bracket", br["eid"], br["part_id"])]
    hw2 = S["hardware_8_32"]
    want += [(name, hw["eid"], pid) for name, pid in hw["parts"].items()]
    want += [(name, hw2["eid"], pid) for name, pid in hw2["parts"].items()]
    if any(k not in inst for k, _, _ in want):
        before = {i["id"] for i in definition()["rootAssembly"]["instances"]}
        for key, eid, pid in want:
            if key in inst:
                continue
            call("POST", f"{asm_path()}/instances", {"documentId": DID, "elementId": eid, "partId": pid,
                                                    "isAssembly": False, "isWholePartStudio": False})
            new = [i for i in definition()["rootAssembly"]["instances"] if i["id"] not in before]
            hit = [i for i in new if i.get("partId") == pid and i.get("elementId") == eid]
            inst[key] = hit[0]["id"]
            before.add(inst[key])
            print(f"  inserted {key:<28} {inst[key]}", flush=True)
            save_state(S)
    # -- 4. start the housing and rod where the mates will want them
    if not A.get("placed"):
        fr = frames(definition())
        set_transform(inst["housing"], fr["H"])
        set_transform(inst["rod"], fr["R"])
        A["placed"] = dict(rear_pin=fr["rear"].round(3).tolist(), clevis_pin=fr["clevis"].round(3).tolist(),
                           hole_to_hole=round(fr["hole_to_hole"], 3), rod_out=round(fr["rod_out"], 3))
        print("  placed:", A["placed"], flush=True)
        save_state(S)
    # -- 5. mates
    am, bm, hm = act["mcs"], br["features"], hw["mcs"]
    hw_names = {name: label for label, name, _ in hardware_mcs()}
    plan = [
        ("U-bracket in the pocket", "FASTENED", fq(bm["MC base"], inst["bracket"]), fq(mcs["bracket pocket"]), None),
        ("P16 rear pin", "REVOLUTE", fq(am["Rear pin"], inst["housing"]), fq(bm["MC pin"], inst["bracket"]), None),
        ("P16 rod slides 0-200 mm", "SLIDER", fq(am["Rod axis (housing)"], inst["housing"]),
         fq(am["Rod axis (rod)"], inst["rod"]), {"limitZMin": "0 mm", "limitZMax": f"{STROKE:g} mm"}),
        ("P16 rod end on the clevis pin", "REVOLUTE", fq(am["Rod pin"], inst["rod"]), fq(mcs["clevis pin"]), None),
    ]
    hm = dict(hm, **S["hardware_8_32"]["mcs"])
    for name in list(hw["parts"]) + list(S["hardware_8_32"]["parts"]):
        label = hw_names[name]
        if "clevis pin" in label:
            other = fq(mcs["clevis pin"])
        elif "rear pin" in label:
            other = fq(bm["MC pin"], inst["bracket"])
        else:
            other = fq(bm["MC base"], inst["bracket"])
        plan.append((f"{name}", "FASTENED", fq(hm[label], inst[name]), other, None))
    mates = A.setdefault("mates", {})
    for name, mtype, q1, q2, lim in plan:
        if name in mates:
            continue
        fid, st = add_asm_feature(mate(name, mtype, q1, q2, lim))
        mates[name] = dict(id=fid, type=mtype, status=st)
        save_state(S)
    # -- 6. pattern the new instances with module 1's other parts
    if not A.get("patterned"):
        feats = call("GET", f"{asm_path()}/features")["features"]
        pat = next(f for f in feats if f.get("name") == PATTERN)
        seeds = next(p for p in pat["parameters"] if p["parameterId"] == "seeds")
        have = {tuple(q["path"]) for q in seeds["queries"]}
        for key in inst:
            if (inst[key],) not in have:
                seeds["queries"].append({"btType": "BTMIndividualOccurrenceQuery-626", "path": [inst[key]]})
        res = call("POST", f"{asm_path()}/features/featureid/{pat['featureId']}", {"feature": pat})
        A["patterned"] = res.get("featureState", {}).get("featureStatus", "?")
        A["pattern_id"] = pat["featureId"]
        print("  pattern:", A["patterned"], flush=True)
        save_state(S)


def readback(S):
    d = definition()
    (OUT / "assembly_definition.json").write_text(json.dumps(d, indent=1) + "\n")
    fr = frames(d)
    ra = d["rootAssembly"]
    occ = {o["path"][0]: M(o["transform"]) for o in ra["occurrences"] if len(o["path"]) == 1}
    inst = S["assembly"]["instances"]
    Th, Tr = occ[inst["housing"]], occ[inst["rod"]]
    rod_out = float((Tr[:3, 3] - Th[:3, 3]) @ Th[:3, 2]) * 1000.0
    rear_h = Th[:3, 3] * 1000.0
    rod_pin = world(Tr, (0.0, 0.0, CLOSED))
    Tb = occ[inst["bracket"]]
    S["readback"] = dict(
        when_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        instances=len(ra["instances"]),
        rod_out_mm=round(rod_out, 3),
        housing_rear_pin_minus_bracket_pin_mm=round(float(np.linalg.norm(rear_h - world(Tb, (0, 0, 0)))), 4),
        rod_pin_minus_clevis_pin_mm=round(float(np.linalg.norm(rod_pin - fr["clevis"])), 4),
        housing_x_dot_leg_x=round(float(Th[:3, 0] @ fr["x_leg"]), 5),
        bracket_x_dot_leg_x=round(float(Tb[:3, 0] @ fr["x_leg"]), 5),
        mate_status={f["featureData"]["name"]: f.get("suppressed") for f in ra.get("features", [])
                     if f.get("featureType") == "mate" and f["featureData"]["name"] in S["assembly"].get("mates", {})},
    )
    mv = call("GET", f"/documents/d/{DID}/w/{WID}/currentmicroversion")
    S["readback"]["microversion"] = mv.get("microversion")
    print(json.dumps(S["readback"], indent=1), flush=True)
    save_state(S)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--readback", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    S = load_state()
    S["api_calls_before_this_run"] = S.get("api_calls_total", 0)
    S.setdefault("document", dict(did=DID, wid=WID, assembly_eid=ASM,
                                  url=f"https://cad.onshape.com/documents/{DID}/w/{WID}/e/{ASM}"))
    if not a.readback:
        print("actuator (Actuonix STEP):", flush=True)
        build_import(S, "actuator", OUT / "p16_200_actuonix.step", "P16-200 actuator (Actuonix STEP)", actuator_mcs())
        print("U-bracket:", flush=True)
        build_bracket(S)
        print("hardware:", flush=True)
        build_import(S, "hardware", OUT / "actuator_hardware.step", "Actuator hardware", hardware_mcs(skip=(SCREW_8_32,)))
        build_import(S, "hardware_8_32", OUT / "actuator_hardware_8-32_screw.step", "Actuator hardware - 8-32 screw",
                     hardware_mcs(only=(SCREW_8_32,)))
        print("assembly:", flush=True)
        build_assembly(S)
    readback(S)
    print("API calls this run:", OC.CALLS["n"], "| total:", S["api_calls_total"])


if __name__ == "__main__":
    main()
