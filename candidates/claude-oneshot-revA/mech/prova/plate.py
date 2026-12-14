# SPDX-License-Identifier: MIT
# Copyright (c) 2026 StratosCore contributors
"""Pack the six STLs for one nominal 220 x 220 mm build plate, two keys."""
import itertools
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
AT = {"frente": [(28, 18)], "fundo": [(118, 18)], "placa": [(24, 117)],
      "tela": [(92, 117)], "volume": [(151, 117)], "botao": [(109, 193), (121, 193)]}
TYPES = """<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>"""
RELS = """<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>"""


def make_plate():
    root = ET.Element("model", unit="millimeter",
                      xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02")
    ET.SubElement(root, "metadata", name="Title").text = "StratosCore | Prova sem baterias"
    resources = ET.SubElement(root, "resources")
    build = ET.SubElement(root, "build")
    for i, (name, locations) in enumerate(AT.items(), 1):
        model = trimesh.load_mesh(HERE / (name + ".stl"))
        obj = ET.SubElement(resources, "object", id=str(i), name=name, type="model")
        mesh = ET.SubElement(obj, "mesh")
        vertices = ET.SubElement(mesh, "vertices")
        for x, y, z in model.vertices:
            ET.SubElement(vertices, "vertex", x=str(x), y=str(y), z=str(z))
        triangles = ET.SubElement(mesh, "triangles")
        for a, b, c in model.faces:
            ET.SubElement(triangles, "triangle", v1=str(a), v2=str(b), v3=str(c))
        for x, y in locations:
            ET.SubElement(build, "item", objectid=str(i), transform=f"1 0 0 0 1 0 0 0 1 {x} {y} 0")
    out = HERE / "StratosCore-prova.3mf"
    with ZipFile(out, "w", ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", TYPES)
        z.writestr("_rels/.rels", RELS)
        z.writestr("3D/3dmodel.model", ET.tostring(root, encoding="utf-8", xml_declaration=True))

    pieces = trimesh.load_scene(out).dump()
    if len(pieces) != 7 or not all(m.is_volume and abs(m.bounds[0, 2]) < .001
                                    and m.bounds[0].min() >= -.001 and m.bounds[1].max() < 220
                                    for m in pieces):
        raise ValueError("Invalid print plate")
    for a, b in itertools.combinations(pieces, 2):
        gap = np.maximum(a.bounds[0] - b.bounds[1], b.bounds[0] - a.bounds[1])
        if max(gap[:2]) < 4:
            raise ValueError("Less than 4 mm between parts")
    print("3MF checked, seven objects on the bed, including two keys")


if __name__ == "__main__":
    make_plate()
