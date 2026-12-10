"""Outer Manchuria pieces for the Vladivostok Short, cut from Natural Earth Russia with shapely.
XMN = land north of the Amur (Treaty of Aigun, 1858); XMS = land east of the Ussuri (Convention of Peking, 1860).
The northern edge (the 1689 Nerchinsk line along the Stanovoy Range) is drawn by hand and is approximate."""
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

import motor as M
import piloto_chile as B

NORTE = [(121.45, 53.33), (121.3, 55.5), (125.0, 55.9), (130.0, 55.4), (134.5, 54.9), (135.3, 54.65)]


def _amur_bajo():
    """Lower Amur from its mouth up to Khabarovsk, as one polyline."""
    segs = M.rio("Amur")
    orden = []
    p = (140.71, 53.11)
    while True:
        s = next((s for s in segs if np.hypot(s[0][0] - p[0], s[0][1] - p[1]) < 0.02 and s not in orden), None)
        if s is None:
            break
        orden.append(s)
        p = s[-1]
    pts = [q for s in orden for q in s]
    k = int(np.argmin([np.hypot(x - 135.04, y - 48.48) for x, y in pts]))
    return pts[:k + 1]


def _poligonos(paises):
    rus = [Polygon(r).buffer(0) for r in paises["RUS"]["rings"] if len(r) > 3]
    rus = unary_union([g for g in rus if g.bounds[2] > 100])
    sur = Polygon(_amur_bajo() + [(134.0, 47.5), (128.0, 42.0), (130.0, 38.0), (150.0, 38.0), (150.0, 53.3)]).buffer(0)
    nor = Polygon(NORTE + [(150.0, 54.65), (150.0, 38.0), (121.0, 38.0), (121.0, 51.5)]).buffer(0)
    oms = rus.intersection(sur)
    omn = rus.intersection(nor).difference(sur)
    return omn, oms


def _anillos(g):
    gs = g.geoms if isinstance(g, MultiPolygon) else [g]
    return [np.array(p.exterior.coords, dtype=np.float64) for p in gs if p.area > 0.002]


def registrar():
    for paises in (B.PAISES, B.paises10()):
        if "XMN" in paises:
            continue
        omn, oms = _poligonos(paises)
        for a3, g in (("XMN", omn), ("XMS", oms), ("XMA", omn.union(oms))):
            rings = [r for r in _anillos(g) if not (r[:, 0].min() > 141.5)]  # leave Sakhalin out
            paises[a3] = {"rings": rings, "name": a3,
                          "bbox": [(r[:, 0].min(), r[:, 1].min(), r[:, 0].max(), r[:, 1].max()) for r in rings]}
    B.ISO2.update(XMN="ru", XMS="ru", XMA="ru")


if __name__ == "__main__":
    from pyproj import Geod
    registrar()
    g = Geod(ellps="WGS84")
    for a3 in ("XMN", "XMS", "XMA"):
        a = sum(abs(g.polygon_area_perimeter(r[:, 0], r[:, 1])[0]) for r in B.PAISES[a3]["rings"]) / 1e6
        print(a3, len(B.PAISES[a3]["rings"]), round(a))
