"""Vegetation of CityGML 2.0: the geometry of a PlantCover (lod*MultiSolid, lod*MultiSurface), a tree
whose place is only a point of an ADE, and the way back to CityGML."""

import xml.etree.ElementTree as ET

import pytest

from pykci.testing import database

VEG = "{http://www.opengis.net/citygml/vegetation/2.0}"
FRN = "{http://www.opengis.net/citygml/cityfurniture/2.0}"
GML = "{http://www.opengis.net/gml}"
SOURCE = "plant_covers.gml"

CONTENT = """
MATCH (o:CityObject) WHERE o.source = $source
RETURN o.id AS id, o.bbox_min_x AS x, o.bbox_min_y AS y,
       COUNT { (o)-[:HAS_LOD_SOLID]->() } AS solids, COUNT { (o)-[:HAS_LOD_SURFACE]->() } AS surfaces,
       COUNT { (o)-[:HAS_LOD_SOLID|HAS_LOD_SURFACE]->()-[:HAS_SURFACE_MEMBER]->(:GeometryPolygon) } AS polygons
"""


@pytest.fixture(scope="module")
def file(data_dir):
    return data_dir / "fixtures" / "vegetation" / SOURCE


def content(driver):
    with driver.session() as sess:
        return {r["id"]: r for r in sess.run(CONTENT, source=SOURCE).data()}


@pytest.fixture(scope="module")
def graph(neo4j_driver, run_module, file):
    database.wipe(neo4j_driver)
    run_module("pykci.ingest_citygml", file, "--target-crs", "EPSG:6677")
    return neo4j_driver


def test_a_plant_cover_has_its_solids_or_surfaces(graph):
    found = content(graph)
    assert set(found) == {"hedge_solids", "hedge_surfaces", "tree_as_a_point", "sign"}
    assert (found["hedge_solids"]["solids"], found["hedge_solids"]["polygons"]) == (2, 12)
    assert (found["hedge_surfaces"]["surfaces"], found["hedge_surfaces"]["polygons"]) == (1, 6)


def test_a_tree_stands_at_the_point_of_its_ade(graph):
    tree = content(graph)["tree_as_a_point"]
    assert tree["solids"] == tree["surfaces"] == 0
    # EPSG:6677 (zone 9: origin 36 N, 139 50' E), x north and y east or the other way round
    assert sorted(round(tree[k]) for k in "xy") == [-35444, -6593]


def test_the_export_writes_each_geometry_where_citygml_has_it(graph, run_module, tmp_path):
    out = tmp_path / SOURCE
    run_module("pykci.export_citygml", "--dataset", "plant_covers", "--out", out)
    root = ET.parse(out).getroot()
    covers = {c.get(GML + "id"): c for c in root.iter(VEG + "PlantCover")}
    assert len(covers["hedge_solids"].findall(f"{VEG}lod1MultiSolid/{GML}MultiSolid/{GML}solidMember/{GML}Solid")) == 2
    assert len(covers["hedge_surfaces"].findall(f"{VEG}lod2MultiSurface/{GML}MultiSurface")) == 1
    assert len(root.findall(f".//{FRN}CityFurniture/{FRN}lod1Geometry/{GML}Solid")) == 1
    assert not [e for c in covers.values() for e in c.iter() if e.tag.endswith("Geometry")]
    point = root.find(".//{https://www.geospatial.jp/iur/uro/3.2}lod0Geometry/" + f"{GML}Point/{GML}pos")
    assert point.text == "35.6805 139.7605 0"
