#!/usr/bin/env python3
"""Monta um .3mf com várias peças (partes) de um mesmo objeto, a partir de STLs.

Uso:  python3 montar_3mf.py saida.3mf "Nome do objeto" Nome1=arq1.stl:#RRGGBB Nome2=arq2.stl:#RRGGBB ...

Cada STL vira uma parte do mesmo objeto, já na posição certa. No Bambu Studio,
Orca e PrusaSlicer basta escolher o filamento/cor de cada parte.
"""
import sys
import zipfile
import numpy as np


def ler_stl(caminho):
    dados = open(caminho, "rb").read()
    if dados[:5] == b"solid" and b"facet" in dados[:300]:
        v = [l.split()[1:] for l in dados.decode().splitlines() if l.lstrip().startswith("vertex")]
        tri = np.array(v, dtype=np.float64).reshape(-1, 3, 3)
    else:
        n = int.from_bytes(dados[80:84], "little")
        rec = np.frombuffer(dados[84:84 + n * 50], dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        tri = rec["v"].astype(np.float64)
    pts = np.round(tri.reshape(-1, 3), 5)
    verts, idx = np.unique(pts, axis=0, return_inverse=True)
    faces = idx.reshape(-1, 3)
    faces = faces[(faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 0] != faces[:, 2])]
    return verts, faces


def malha_xml(verts, faces):
    vs = "".join(f'<vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in verts)
    ts = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in faces)
    return f"<mesh><vertices>{vs}</vertices><triangles>{ts}</triangles></mesh>"


def main():
    saida, nome_obj, *pecas = sys.argv[1:]
    itens = []
    for p in pecas:
        nome, resto = p.split("=", 1)
        arq, cor = resto.rsplit(":", 1)
        itens.append((nome, arq, cor))

    mats = "".join(f'<base name="{n}" displaycolor="{c}FF"/>' for n, _, c in itens)
    objs, comps = [], []
    for i, (nome, arq, _) in enumerate(itens):
        oid = i + 2
        objs.append(f'<object id="{oid}" name="{nome}" type="model" pid="1" pindex="{i}">'
                    f"{malha_xml(*ler_stl(arq))}</object>")
        comps.append(f'<component objectid="{oid}"/>')
    pai = len(itens) + 2
    modelo = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<model unit="millimeter" xml:lang="pt-BR" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
        f'<metadata name="Title">{nome_obj}</metadata>'
        f'<resources><basematerials id="1">{mats}</basematerials>{"".join(objs)}'
        f'<object id="{pai}" name="{nome_obj}" type="model"><components>{"".join(comps)}</components></object>'
        f'</resources><build><item objectid="{pai}"/></build></model>'
    )
    tipos = ('<?xml version="1.0" encoding="UTF-8"?>'
             '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
             '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
             "</Types>")
    rels = ('<?xml version="1.0" encoding="UTF-8"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", tipos)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", modelo)
    print(saida, [n for n, _, _ in itens])


if __name__ == "__main__":
    main()
