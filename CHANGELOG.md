# Changelog

Notable changes of pykci. The numbers in brackets are pull requests. A change that needs an
existing graph to be built again is marked **rebuild**.

## v1.1 (unreleased)

The package version follows the tags from here on (1.1.0; it said 0.2.0 before).

### Added

- CityGML 3.0: codec for reading and writing (buildings, transportation with spaces and markings,
  city furniture, vegetation, Dynamizers, versions), with the losses of a conversion reported and an
  offline XSD validation [#19]; the CityGML 3.0 XML schemas [#21]; building content: storeys,
  building units, constructive elements, rooms and point clouds [#22]
- `export-citygml --source-file` and `--each-source-file`: rebuild the files a Dataset was ingested
  from [#26]
- 3D Tiles for CityGML 3.0 content: spaces, templates, bridge parts [#19]; `--geoid-offset`, and a
  warning when PROJ has no geoid grid
- Provenance: the source types `sensed` and `derived`; labels are taken from the node as well as
  from the property name [#18]
- A batch runner for the benchmark questions with language models [#20]
- A test suite with a throwaway database, contract tests for commands, schema and repeated code,
  and `TESTING.md` [#23]

### Changed

- pykci is a package (`src/pykci`) with one command line, `pykci <command>`; the former scripts keep
  running [#23]
- Geometry without a `gml:id` gets the same node id in every run [#24] (**rebuild** to have them)
- Input in CityGML 1.0 is refused with a hint to `upgrade-citygml` [#27]

### Fixed

- All geometry of a LoD3 facade is read, and every OpenStreetMap tag is kept [#25] (**rebuild**)
- Vegetation of CityGML 2.0: the solids and surfaces of a `PlantCover` are read, and a tree that has only a
  point in an ADE gets its place (**rebuild**); the export writes the solids of furniture, vegetation and
  generic objects back where CityGML has them
- `ingest-osm` no longer puts every OSM feature into the first District when a Dataset covers several
- `ingest-citygml --source-type` with `--dataset-name` writes the provenance in one pass after the last file; it
  read the whole graph once per file before. Rings and curves are left out like all other geometry nodes
- Hamburg's municipality key [#27]
- `inventory --help`; XML comments in the input [#17]
- Reading large files: the ids of geometry without a `gml:id` took quadratic time in long lists (a lake with 70,000
  surfaces: half an hour, now seconds; the ids are the same), and every label the ingest looks up by id has an index
  (`BuildingInstallation`, `Opening`, `Room` and others had none)

## v1.0, 2026-10-18

The version behind the AuthentiCity 1.0 graphs (Hamburg, Helsinki, Zurich, New York, Tokyo;
[doi:10.5281/zenodo.21547211](https://doi.org/10.5281/zenodo.21547211)).

- Ingestion of CityGML into Neo4j with a compact schema, and export back to CityGML
- Enrichment with OpenStreetMap, with predicted roof materials and with reconstructed LoD3 facades
- Tiled 3D Tiles 1.1 with semantic attributes and their provenance
- Benchmark questions with reference queries, and the evaluation of language models
- Docker setup and documentation
