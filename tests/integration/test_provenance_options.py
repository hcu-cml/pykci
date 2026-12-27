"""--source-type / --method / --method-version of the CityGML 2.0 ingest: on which nodes they are written,
for a file of its own and for the tiles of one Dataset (there in one pass after the last file)."""

import pytest

from pykci.testing import database

FILES = ("input/citygml/FZK-Haus/FZK-Haus-LoD3-KIT-IAI-KHH-B36-V1.gml", "eval/fixtures/new_elements_test.gml")
OPTIONS = ("--source-type", "reconstructed", "--method", "test-method", "--method-version", "1.0")

LABELS = """
MATCH (n) WHERE n.source IS NOT NULL
RETURN [l IN labels(n) WHERE l <> 'Entity'] AS labels, n.source_type AS source_type,
       n.method AS method, n.method_version AS version, count(*) AS nodes
"""


def written(driver) -> tuple[set, set]:
    """(labels of the nodes with the provenance, labels of the nodes without it)"""
    with driver.session() as sess:
        rows = sess.run(LABELS).data()
    given = {tuple(sorted(r["labels"])) for r in rows
             if (r["source_type"], r["method"], r["version"]) == ("reconstructed", "test-method", "1.0")}
    none = {tuple(sorted(r["labels"])) for r in rows if (r["source_type"], r["method"], r["version"]) == (None,) * 3}
    assert sum(1 for r in rows if tuple(sorted(r["labels"])) in given | none) == len(rows)
    return given, none


@pytest.mark.parametrize("tiled", [False, True])
def test_the_provenance_is_on_features_and_surfaces_and_not_on_their_geometry(neo4j_driver, run_module, repo, tiled):
    database.wipe(neo4j_driver)
    run_module("pykci.ingest_citygml", *(repo / f for f in FILES), *OPTIONS,
               *(("--dataset-name", "two files") if tiled else ()))
    given, none = written(neo4j_driver)
    assert {("Building",), ("BoundarySurface",), ("Opening",), ("Dataset",)} <= given
    assert not given & none
    assert none and all(any(name.startswith("Geometry") for name in labels) for labels in none)
    assert not any(name.startswith("Geometry") and name != "GeometryPrototype" for labels in given for name in labels)
