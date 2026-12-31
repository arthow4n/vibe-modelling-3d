"""Preserve original measurements separately from the family decision.

Make the small source index after inspecting fresh outputs. A changed
measurement or design invalidates the retained study, including the misses.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
NOTES=HERE/"notes"
MANIFEST=NOTES/"tested.json"
ASSEMBLY="docs/reviews/pixel-harbour-f8dffb0ca127.html"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def sources():
    family=json.loads((HERE.parent/"pixel_arc/notes/verification_sources.json").read_text())
    inputs=next(c["inputs"] for c in family["candidates"] if c["variant"]=="harbour")
    excluded={"model/pixel_harbour/notes/tested.json"}
    return {f:digest(REPO/f) for f in inputs if f not in excluded}


def validate():
    expected=json.loads(MANIFEST.read_text())
    current=sources()
    if expected!=current:
        changed=sorted(k for k in expected.keys()|current.keys() if expected.get(k)!=current.get(k))
        raise ValueError("Stale study inputs: "+", ".join(changed))


def read(name):
    return json.loads((NOTES/(name+".json")).read_text())


def install(path):
    report=json.loads(path.read_text())
    assert report["ok"] and report["source_sha256"]==digest(HERE/"guide.py")
    fields=("samples","status","moving","fixed","moves","first_failed",
            "maximum_sampled_overlap","requirement")
    steps={i["name"]:{k:v for k,v in i["evidence"].items() if k in fields}
           for i in report["inspections"]}
    revision=report["review"]["revision"]
    assert revision in ASSEMBLY
    return dict(guide=report["source_sha256"],revision=revision,steps=steps)


def hands(root):
    # Keep both the native angles and the independent skin and capsule
    # comparisons. The recorded poses can be replayed without refitting.
    names=[f"controls/{f.stem}" for f in sorted((root/"controls").glob("*.result"))]
    for folder in ("newctl","outer"):
        names.extend(f"{folder}/{f.stem}" for f in sorted((root/folder).glob("*.result")))
    assert len(names)==18+7+5
    names+=["h3","h4","h5",*(f"{n}{i}" for n in ("xsweep","gsweep") for i in (-24,0,24))]
    result={}
    for name in names:
        trial=json.loads((root/(name+".result")).read_text())
        assert trial["input"]==json.loads((root/(name+".json")).read_text())
        assert len(trial["observations"])==len(trial["input"]["poses"])
        result[name]=trial
    return result


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    mode=sys.argv[1]
    if mode=="index":
        MANIFEST.write_text(json.dumps(sources(),indent=2,sort_keys=True)+"\n")
        validate()
    elif mode=="hands":
        result=hands(Path(sys.argv[2]))
        (NOTES/"hands.json").write_text(json.dumps(result,allow_nan=False,separators=(',',':'))+"\n")
    elif mode=="installation":
        result=install(Path(sys.argv[2]))
        (NOTES/"installation.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    else:
        raise ValueError(mode)
