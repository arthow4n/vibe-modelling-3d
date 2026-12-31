"""Questions for the rejected Harbour study. No inferred physical passes."""
from dataclasses import replace
from functools import cache
import json

from product_verification import Check, Evidence, Status
from model.pixel_arc.verification import BANK, bank_evidence, rectangles
from model.pixel_harbour import harbour as h, records

H="model/pixel_harbour/"
OPEN=Status.INCONCLUSIVE


def provide(plan,cases):
    if not __debug__:
        raise RuntimeError("Enable CAD assertions")
    checks=[Check("bank",BANK,lambda:(bank_evidence(h.fitted(),rectangles(),plan.scope,cases),))]

    @cache
    def loaded(name):
        return records.read(name)

    @cache
    def current():
        records.validate()
        packed=json.loads((records.REPO/"docs/objects/pixel-harbour.json").read_text())
        if packed["model"]!=records.digest(records.HERE/"harbour.py"):
            raise ValueError("Viewer and solids disagree")

    def add(parent,key,measure,ref):
        targets=(("pixel."+parent,key),)
        def run():
            try:
                current()
                status,data=measure()
                summary=json.dumps(data,allow_nan=False,sort_keys=True)
            except (OSError,ValueError,KeyError,IndexError,AssertionError) as err:
                summary="Unverified retained evidence "+str(err)
                status=OPEN
            yield Evidence(key,targets,status,summary,H+ref,plan.scope)
        checks.append(Check(key,targets,run))

    def alignment():
        r=loaded("support")
        assert r["poses"]==12960 and r["height_cases"]==8016 and len(r["extra_discs"])==18
        assert {k:(v["placements"],v["turns"]) for k,v in r["groups"].items()}=={
            "bank":(162,72),"discs":(18,72)}
        ok=r["base"]["bank"] and r["base"]["discs"] and min(r["nominal_gap_mm"].values())>0
        # The hoop rotates around Z at constant height. No swivel angle
        # can close this nominal gap. Height errors are tested separately.
        return (Status.PASS if ok else Status.FAIL),dict(groups=r["groups"],poses=r["poses"],
            nominal_gap_mm=r["nominal_gap_mm"],fixed=r["continuous"],extra=r["extra_discs"])

    def balance():
        r=loaded("support")
        assert len(r["ridges"])==6 and r["crest"]["load_y_mm"]==[1.,9.]
        failed=r["crest"]["tilt_deg"]>.5 or not r["base"]["height"]
        return (Status.FAIL if failed else OPEN),dict(crest=r["crest"],ridge=r["ridges"],
            adverse_clearance_mm=r["worst_gap_mm"],sampled_play_mm=r["play_mm"],
            fixed_support=r["continuous"],unresolved="Load and actual height field")

    def hand(phase):
        rows=loaded("hands")
        def path(name):
            r=rows[name]
            assert len(r["input"]["poses"])==len(r["observations"])
            return r["observations"]
        dense=path("newctl/dense")
        broken=path("newctl/shift")
        assert len(dense)==77 and all(p["problem"] is None for p in dense)
        assert len(broken)==20 and all(p["problem"] for p in broken)
        assert len([n for n in rows if n.startswith("controls/flat")])==12
        fits={n:path(n) for n in ("h3","h4","h5")}
        assert [len(v) for v in fits.values()]==[5,3,3]
        normal=fits["h3"][0]["measurements"]["loop"]
        assert normal["middle"][1]<0<normal["gap"][0]
        if phase=="approach":
            rest=loaded("starts")
            assert set(rest)=={f"rest{a}-{yaw}" for a in (-24,0,24) for yaw in range(0,360,90)}
            independent={}
            for name,run in rest.items():
                entry=run["input"]
                assert name==f"rest{int(entry['diagonal'])}-{int(entry['yaw'])}"
                assert entry["fold"]==[0.,5.,10.,15.]
                assert len(entry["poses"])==len(run["observations"])==4
                independent[name]=[dict(fold_deg=a,problem=p["problem"],
                    gap=p["measurements"]["loop"]["gap"],
                    opening_arm_mm=p["measurements"]["loop"].get("openingArm"))
                    for a,p in zip(entry["fold"],run["observations"],strict=True)]
            return OPEN,dict(starts={k:v[0] for k,v in fits.items()},external_rest=independent,
                external=path("controls/sweep0pocket")[0],
                unresolved="Attempted poses fail. No successful folded external pickup control.")
        if phase=="transfer":
            return OPEN,dict(poses=fits,dense_open_control=len(dense),lateral_negative=len(broken),
                unresolved="Insertion only. No sustained physical opening, carry or return.")
        return OPEN,dict(opening_arm_mm=normal["openingArm"],
            visible_gap_mm=normal["gap"][0],normal=normal["normal"],
            unresolved="No valid force at a gap or equilibrated hand after pocket support ends.")

    def retention():
        rows=loaded("parts")["paths"]
        play=loaded("retention")
        assert len(rows)==45 and len(play["witnesses"])==36
        assert len({r["yaw"] for r in rows})==5
        blocked=[r for r in rows if max(r[n]["overlap_mm3"] for n in h.NAMES if n!="loop")>.001]
        assert any(p["fold"]==110 for p in blocked)
        failed=any(p["fold"]<=90 for p in blocked)
        return (Status.FAIL if failed else OPEN),dict(count=len(rows),overtravel=blocked,
            displacements=play,unresolved="Off-axis reactions, escape under deformation, wear and drag")

    def bulk():
        g=loaded("guards")
        probes=json.loads((records.REPO/"docs/objects/pixel-harbour-room.json").read_text())
        assert len(probes)==17
        hits=[q for q in probes if q["diameter_mm"]==23 and max(
            q[k+"_mm3"] for k in ("loop","back","floor"))>.001]
        return OPEN,dict(height_mm=g["thickness_mm"],above_3_4_mm3=g["added_mm3"],
            comparison="Key 17.60 mm, 4.598 cm3 above 3.40 mm. See model/pixel_key/notes/checks.md",
            opening=loaded("parts")["aperture"],straight_tests=probes,interferences_23=len(hits),
            unresolved="No comfort or bulk acceptance. The back reduces usable finger space.")

    def assembly():
        r=loaded("installation")
        assert r["guide"]==records.digest(records.HERE/"guide.py")
        assert r["revision"] in records.ASSEMBLY
        steps=r["steps"]
        assert list(steps)==["loop","floor","phone","rim"]
        assert [s["samples"] for s in steps.values()]==[13,13,13,19]
        assert all(steps[k]["status"]=="passed" for k in ("loop","floor","phone"))
        assert steps["rim"]["first_failed"]["overlap_mm3"]>1.
        return steps

    def stack():
        return OPEN,dict(pairs=loaded("parts")["pairs"],steps=assembly(),
            unresolved="Relaxed rim intersects during fit. No elastic recovery or load retention proof.")

    def access():
        r=loaded("parts")["openings"]
        assert len(r)==13
        blocked=[q for q in r if max(q[k]["overlap_mm3"] for k in ("rim","back"))>.001]
        return (Status.FAIL if blocked else OPEN),dict(gauges=r,blocked=blocked,guard=loaded("guards"))

    def kit():
        d=loaded("jobs")
        for key,count,material in [("rigid",3,"PETG"),("soft",1,"TPU")]:
            job=d[key]
            assert job["solids"]==count and job["enclosed_voids"]==0
            assert job["settings"]["filament_type"]==[material]
            assert job["step_sha256"]==records.digest(records.HERE/(key+".step"))
            cad=job["orca"]["cad"]
            assert cad["step_sha256"]==job["step_sha256"] and cad["stl_sha256"]==job["stl_sha256"]
            assert cad["source_sha256"]==records.digest(records.HERE/(key+".py"))
            assert job["max_coordinate_error_mm"]<.005 and job["max_relative_volume_error"]<.001
        return OPEN,dict(steps=assembly(),jobs={k:j["step_sha256"] for k,j in d.items()},
            unresolved="Matching exchange bodies. Assembly requires unproved rim stretch and recovery.")

    def sliced():
        jobs=loaded("jobs")
        for name,d in jobs.items():
            settings=d["settings"]
            assert settings["printer_model"]=="Qidi Q2C" and settings["nozzle_diameter"]==["0.4"]
            assert settings["layer_height"]=="0.2"
            for record in d["orca"]["profiles"].values():
                assert records.digest(records.REPO/record["file"])==record["sha256"]
            assert d["commands"]["edge_mm"]>0 and d["orca"]["primary_gcode_sha256"]
            assert d["orca"]["temperatures"]["q2c_starts"][0]["verified"]
        missed=sum(d["commands"]["misses"] for d in jobs.values())
        return (Status.FAIL if missed else OPEN),dict(total_missed_starts=missed,
            jobs={n:dict(settings=d["settings"],commands=d["commands"],
                         support=d["orca"]["support_probe"]) for n,d in jobs.items()})

    def review():
        movies=loaded("movies")
        assert set(movies)=={"use","assembly"}
        for r in movies.values():
            assert r["silent"] and r["captions"] and r["changed"]>400
            assert r["width"]==1280 and r["height"]==720 and r["seconds"]>8.
        assert "docs/reviews/"+movies["assembly"]["file"]==records.ASSEMBLY
        return OPEN,dict(movies=movies,assembly=assembly(),
            unresolved="Mechanism and full gauge shown. Successful human pickup is absent.")

    add("seat","alignment",alignment,"support.py")
    add("seat","balance",balance,"support.py")
    for phase in ("approach","transfer","hold"):
        add("pickup",phase,lambda p=phase:hand(p),"notes/control.md")
    add("motion","retention",retention,"retention.py")
    add("profile","bulk",bulk,"room.py")
    add("fit","stack",stack,"guide.py")
    add("protect","access",access,"parts.py")
    add("make","kit",kit,"notes/checks.md")
    add("make","slice",sliced,"paths.py")
    add("review","use",review,"notes/checks.md")
    return replace(plan,checks=tuple(checks))
