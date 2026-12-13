"""Build the Territory Intake scene from the prototype's own synthetic run.

    py data-build/make_territory.py ["G:/My Drive/02 Projects/Territory Intake"]

Reads the synthetic submissions, the synthetic reference layers and the outputs of run 20260809T101145Z-cc844a,
and writes src/data/territory.json: SVG paths in a 1000 x 640 box plus the verdicts for each record. Everything in
the source is invented. No coordinates are written, only screen positions, so the file cannot be placed on a map.
"""
import json
import sys
from math import cos, radians
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import MultiPolygon, Point, Polygon

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else "G:/My Drive/02 Projects/Territory Intake")
RUN = "20260809T101145Z-cc844a"
OUT = Path(__file__).resolve().parent.parent / "src" / "data" / "territory.json"
W, H, PAD = 1000, 640, 24

# The reason each returned record was sent back, in plain words.
REASON = {
    "ATTR_ID_DUPLICATE": "The same ID is used for two boundaries in one file",
    "ATTR_FIELD_NULL": "Tenure status is empty",
    "GEOM_INVALID": "The boundary crosses itself",
    "ATTR_CONDITIONAL_MISSING": "Consent is marked granted but no consent document is cited",
    "ATTR_DOMAIN": "Tenure status 'pending_title' is not an allowed value",
}
LAYER = {
    "Protected areas": "protected",
    "Mining concessions": "mining",
    "Logging concessions": "logging",
    "State classified forest": "forest",
    "Submitted territories": "territory",
}


def submissions():
    parts = []
    for f in ["RFM_territoires_2026.geojson", "KLT_territories_2026/KLT_territories_2026.shp", "SAM_territories_2026.gpkg"]:
        g = gpd.read_file(SRC / "demo_data" / "submissions" / f).to_crs(4326)
        g["source"] = Path(f).name + (":territories" if f.endswith(".gpkg") else "")
        g["row"] = range(1, len(g) + 1)
        parts.append(g[["source", "row", "geometry"]])
    return pd.concat(parts, ignore_index=True)


def main():
    book = SRC / "outputs" / f"internal_review_{RUN}.xlsx"
    rec = pd.read_excel(book, sheet_name="Records")
    fnd = pd.read_excel(book, sheet_name="Findings")
    cau = pd.read_excel(book, sheet_name="Cautions")
    undeclared = set(cau.loc[cau["Code"] == "DISC_SENSITIVITY_UNDECLARED", "Territory"])
    man = json.loads((SRC / "outputs" / f"redaction_manifest_{RUN}.json").read_text(encoding="utf-8"))
    rel = gpd.read_file(SRC / "outputs" / f"external_release_{RUN}.geojson").to_crs(4326)
    released_as = {r["territory_id"]: r["geometry_released_as"] for r in man["released"]}

    sub = submissions()
    sub["Record"] = sub["source"] + "#" + sub["row"].astype(str)
    refs = {k: gpd.read_file(SRC / "demo_data" / "reference" / f"{k}.geojson").to_crs(4326)
            for k in ["protected_areas", "mining_concessions", "logging_concessions", "state_forest", "admin_units"]}

    # Frame on the submitted territories with a margin, equirectangular scaled at the mid latitude.
    x0, y0, x1, y1 = sub.total_bounds
    mx, my = (x1 - x0) * 0.06, (y1 - y0) * 0.06
    x0, y0, x1, y1 = x0 - mx, y0 - my, x1 + mx, y1 + my
    k = cos(radians((y0 + y1) / 2))
    s = min((W - 2 * PAD) / ((x1 - x0) * k), (H - 2 * PAD) / (y1 - y0))
    ox = (W - (x1 - x0) * k * s) / 2
    oy = (H - (y1 - y0) * s) / 2

    def xy(lon, lat):
        return round(ox + (lon - x0) * k * s, 1), round(oy + (y1 - lat) * s, 1)

    def ring(coords):
        pts = [xy(c[0], c[1]) for c in coords]
        return "M" + "L".join(f"{a},{b}" for a, b in pts) + "Z"

    def path(geom):
        if geom is None or geom.is_empty:
            return ""
        polys = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
        out = []
        for p in polys:
            if not isinstance(p, Polygon):
                continue
            out.append(ring(p.exterior.coords))
            out += [ring(i.coords) for i in p.interiors]
        return "".join(out)

    def clipped(geom):
        from shapely.geometry import box
        return geom.intersection(box(x0, y0, x1, y1))

    layers = []
    names = {"protected_areas": "pa_name", "mining_concessions": "holder", "logging_concessions": "holder",
             "state_forest": "reserve_name", "admin_units": "adm2_name"}
    kinds = {"protected_areas": "protected", "mining_concessions": "mining", "logging_concessions": "logging",
             "state_forest": "forest", "admin_units": "admin"}
    for key, g in refs.items():
        for _, r in g.iterrows():
            geom = clipped(r.geometry)
            if not geom.is_empty:
                layers.append({"kind": kinds[key], "name": str(r[names[key]]), "d": path(geom)})

    layer_geom = {kinds[key]: g.geometry.union_all() for key, g in refs.items() if key != "admin_units"}

    records = []
    for i, r in rec.iterrows():
        geom = sub.loc[sub["Record"] == r["Record"], "geometry"].iloc[0]
        tid = r["Territory ID"]
        accepted = r["Intake status"] == "accepted"
        shareable = r["Disclosure"] == "shareable"
        f = fnd[(fnd["Record"] == r["Record"]) & (fnd["Code"] != "FIND_ADMIN_SPAN")]
        overlaps = [
            {"layer": LAYER.get(x["Layer"], "other"), "with": str(x["Counterpart"]), "ha": round(float(x["Overlap ha"])),
             "pct": round(float(x["% of territory"]), 1), "incidental": x["Materiality"] == "incidental"}
            for _, x in f.sort_values("Overlap ha", ascending=False).iterrows()
        ]
        label = geom.representative_point() if geom.is_valid else geom.buffer(0).representative_point()
        out = {
            "n": i + 1,
            "id": tid,
            "name": str(r["Territory name"]),
            "partner": r["Partner"],
            "method": str(r["Mapping method"]).replace("_", " "),
            "ha": round(float(r["Computed area ha"])),
            "accepted": accepted,
            "reason": None if accepted else REASON[r["Returned because"]],
            "consent": r["Consent"],
            "shareable": shareable,
            "sensitivity": r["Sensitivity (resolved)"],
            "undeclared": tid in undeclared,
            "released": accepted and shareable,
            "as": released_as.get(tid) if accepted and shareable else None,
            "valid": bool(geom.is_valid),
            "overlaps": overlaps,
            "d": path(geom),
            "label": xy(label.x, label.y),
        }
        # The ground each material overlap covers, so the page can show it. Incidental overlaps are left out.
        if geom.is_valid:
            hits = [layer_geom[x["layer"]] for x in overlaps if not x["incidental"] and x["layer"] in layer_geom]
            if any(x["layer"] == "territory" and not x["incidental"] for x in overlaps):
                others = sub[(sub["Record"] != r["Record"]) & sub.geometry.is_valid].geometry.union_all()
                hits.append(others)
            if hits:
                ov = geom.intersection(gpd.GeoSeries(hits, crs=4326).union_all())
                out["ov"] = path(ov)
        # T-RFM-04's name was planted garbled (UTF-8 read as Latin-1). Show the repaired name and say what arrived.
        try:
            fixed = out["name"].encode("latin-1").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            fixed = out["name"]
        if fixed != out["name"]:
            out["garbled"], out["name"] = out["name"], fixed
        if out["released"]:
            g = rel.loc[rel["territory_id"] == tid, "geometry"].iloc[0]
            out["rel"] = {"pt": xy(g.x, g.y)} if isinstance(g, Point) else {"d": path(g)}
        records.append(out)

    # The prototype's invented names include words that are also real places in Central Africa (Ikelemba, Lokoro,
    # Ngombe), and company names that sound real. None of them is published: partners become A, B and C, territories
    # get IDs only, and every reference area gets a numbered generic label. Only the planted garbled word stays.
    partner = {"RFM": "A", "KLT": "B", "SAM": "C"}
    rename = lambda tid: partner[tid.split("-")[1]] + "-" + tid.split("-")[2]
    generic = {"protected": "Protected area", "mining": "Mining permit", "logging": "Logging concession",
               "forest": "State forest", "admin": "District"}
    label_of, count = {}, {}
    for l in layers:
        if l["name"] not in label_of:
            count[l["kind"]] = count.get(l["kind"], 0) + 1
            label_of[l["name"]] = f"{generic[l['kind']]} {count[l['kind']]}"
        l["name"] = label_of[l["name"]]
    for r in records:
        r["id"], r["partner"] = rename(r["id"]), partner[r["partner"]]
        r["name"] = "Rivière" if r.get("garbled") else ""
        if r.get("garbled"):
            r["garbled"] = "RiviÃ¨re"
        for o in r["overlaps"]:
            o["with"] = rename(o["with"]) if o["layer"] == "territory" else label_of[o["with"]]

    # Every figure on the page is checked against the run before the file is written.
    assert len(records) == man["records_considered"] == 18
    assert sum(r["accepted"] for r in records) == 12
    assert sum(r["shareable"] for r in records) == 16
    assert sum(r["released"] for r in records) == man["records_released"] == 10
    assert len(man["withheld"]) == 8

    ind = pd.read_excel(book, sheet_name="Indicators")
    val = dict(zip(ind["Indicator"], ind["Value"]))
    stats = {
        "records": 18,
        "accepted": 12,
        "shareable": 16,
        "released": 10,
        "withheld": 8,
        "gross": round(float(val["Accepted area, gross (ha)"])),
        "net": round(float(val["Accepted area, net (ha)"])),
        "double": round(float(val["Double counted by a plain sum (ha)"])),
        "dropped": len(man["attributes_dropped"]),
        # The end-to-end test asserts every planted condition except the incidental-overlap variant, which it counts
        # under the territory overlap check: 27 planted, 26 asserted.
        "checks": len(json.loads((SRC / "demo_data" / "planted_conditions.json").read_text(encoding="utf-8"))) - 1,
    }
    OUT.write_text(json.dumps({"w": W, "h": H, "run": RUN, "stats": stats, "layers": layers, "records": records},
                              ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"wrote {OUT.name}: {len(layers)} reference shapes, {len(records)} records, {OUT.stat().st_size // 1024} KB")
    print(stats)


if __name__ == "__main__":
    main()
