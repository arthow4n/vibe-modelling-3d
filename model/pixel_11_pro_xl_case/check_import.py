"""Regression for collapsed mic triangles and split swivel seam on V4S.

Run after exporting. An optional saved Orca project checks its actual STEP
import by index, before any welding of coincident positions.
"""
from collections import Counter
from pathlib import Path
from execution.print_mesh import artifact_bytes
import struct
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

import cadquery as cq

ROOT = Path(__file__).parent
CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"


def validate(points, faces):
    edges = Counter()
    for a,b,c in faces:
        p,q,r = (points[i] for i in (a,b,c))
        assert len({p,q,r}) == 3, ("collapsed facet", p,q,r)
        edges.update(((a,b),(b,c),(c,a)))
    assert edges
    bad = [(a,b) for (a,b),count in edges.items() if count != 1 or edges[b,a] != 1]
    assert not bad, (len(bad), "unpaired or repeated edges", bad[:4])


def indexed_stl(path):
    raw = artifact_bytes(path)
    assert len(raw) == 84 + struct.unpack_from("<I", raw, 80)[0]*50
    lookup = {}
    faces = []
    for row in struct.iter_unpack("<12fH", memoryview(raw)[84:]):
        faces.append(tuple(lookup.setdefault(row[i:i+3],len(lookup)) for i in (3,6,9)))
    points = list(lookup)
    validate(points,faces)
    return points,faces


def meshes(path):
    with ZipFile(path) as package:
        assert package.testzip() is None
        for name in package.namelist():
            if name.endswith(".model"):
                for mesh in ET.fromstring(package.read(name)).findall(".//{*}mesh"):
                    points = [tuple(float(v.attrib[k]) for k in "xyz") for v in mesh.find("{*}vertices")]
                    faces = [tuple(int(t.attrib[k]) for k in ("v1","v2","v3"))
                             for t in mesh.find("{*}triangles")]
                    validate(points,faces)
                    yield points,faces


def fallback(points, faces):
    """One model object keeps the guard beside the shell. No slicer state."""
    path = ROOT/"supported_case.3mf"
    model = ET.Element("model", xmlns=CORE, unit="millimeter")
    obj = ET.SubElement(ET.SubElement(model,"resources"),"object",id="1",type="model")
    mesh = ET.SubElement(obj,"mesh")
    vertices = ET.SubElement(mesh,"vertices")
    for x,y,z in points:
        ET.SubElement(vertices,"vertex",x=str(x),y=str(y),z=str(z))
    triangles = ET.SubElement(mesh,"triangles")
    for a,b,c in faces:
        ET.SubElement(triangles,"triangle",v1=str(a),v2=str(b),v3=str(c))
    ET.SubElement(ET.SubElement(model,"build"),"item",objectid="1")
    types = ET.Element("Types",xmlns="http://schemas.openxmlformats.org/package/2006/content-types")
    ET.SubElement(types,"Default",Extension="rels",ContentType="application/vnd.openxmlformats-package.relationships+xml")
    ET.SubElement(types,"Default",Extension="model",ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml")
    rels = ET.Element("Relationships",xmlns="http://schemas.openxmlformats.org/package/2006/relationships")
    ET.SubElement(rels,"Relationship",Target="/3D/3dmodel.model",Id="rel1",
                  Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel")
    with ZipFile(path,"w") as package:
        for name,xml in (("[Content_Types].xml",types),("_rels/.rels",rels),("3D/3dmodel.model",model)):
            package.writestr(ZipInfo(name),ET.tostring(xml,encoding="utf-8",xml_declaration=True),
                             compress_type=ZIP_DEFLATED)
    assert list(meshes(path)) == [(points,faces)]


def main(projects):
    with TemporaryDirectory() as work:
        for stem in ("supported_case","supported_trial","buttons","compact_ring"):
            points,faces = indexed_stl(ROOT/(stem+".stl"))
            shape = cq.importers.importStep(str(ROOT/(stem+".step"))).val()
            assert shape.isValid()
            target = Path(work)/"roundtrip.stl"
            shape.exportStl(str(target),tolerance=.003,angularTolerance=.5,relative=False)
            _, regenerated = indexed_stl(target)
            print(stem,"STL and STEP remesh",len(faces),len(regenerated))
            if stem == "supported_case":
                fallback(points,faces)
    for project in projects:
        counts = [len(faces) for _,faces in meshes(project)]
        assert counts, "Save a model project, not a sliced print package"
        print(project,counts)


if __name__ == "__main__":
    main(sys.argv[1:])
