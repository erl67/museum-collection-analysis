-- Phase 1. The source export and independent findings have separate ownership.
PRAGMA foreign_keys = ON;
PRAGMA page_size = 32768;
CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE screening (
  source_row INTEGER PRIMARY KEY CHECK (source_row >= 2),
  specimen_id TEXT NOT NULL UNIQUE,
  gbifID TEXT NOT NULL UNIQUE,
  occurrenceID TEXT NOT NULL UNIQUE,
  catalogNumber TEXT NOT NULL,
  museum_class TEXT NOT NULL,
  gbif_class TEXT NOT NULL,
  disposition TEXT NOT NULL CHECK (disposition IN ('included','ambiguous','excluded')),
  reason TEXT NOT NULL
);
CREATE TABLE identifications (
  identification_id TEXT PRIMARY KEY,
  verbatimScientificName TEXT NOT NULL, higherClassification TEXT NOT NULL,
  identificationQualifier TEXT NOT NULL, verbatimIdentification TEXT NOT NULL, verbatimTaxonRank TEXT NOT NULL,
  name_form TEXT NOT NULL, name_genus TEXT NOT NULL, name_epithet TEXT NOT NULL, third_epithet TEXT NOT NULL,
  museum_order TEXT NOT NULL, museum_family TEXT NOT NULL, museum_label TEXT NOT NULL,
  wiki_level TEXT NOT NULL, wiki_query TEXT NOT NULL, wiki_url TEXT NOT NULL,
  UNIQUE(verbatimScientificName, higherClassification, identificationQualifier, verbatimIdentification, verbatimTaxonRank)
) WITHOUT ROWID;
CREATE TABLE specimens (
  specimen_id TEXT PRIMARY KEY REFERENCES screening(specimen_id),
  identification_id TEXT NOT NULL REFERENCES identifications(identification_id),
  scope_note TEXT NOT NULL, atlas_layer TEXT NOT NULL, catalogue_url TEXT NOT NULL,
  UNIQUE(specimen_id,identification_id)
) WITHOUT ROWID;
CREATE INDEX specimens_by_id ON specimens(identification_id);
CREATE TABLE ambiguous_records (
  specimen_id TEXT PRIMARY KEY REFERENCES screening(specimen_id),
  candidate_id TEXT NOT NULL, detail TEXT NOT NULL, atlas_layer TEXT NOT NULL, catalogue_url TEXT NOT NULL
) WITHOUT ROWID;
CREATE TRIGGER specimen_partition BEFORE INSERT ON specimens
WHEN (SELECT disposition FROM screening WHERE specimen_id=NEW.specimen_id) <> 'included'
BEGIN SELECT RAISE(ABORT,'Specimen must be in the included partition'); END;
CREATE TRIGGER ambiguous_partition BEFORE INSERT ON ambiguous_records
WHEN (SELECT disposition FROM screening WHERE specimen_id=NEW.specimen_id) <> 'ambiguous'
BEGIN SELECT RAISE(ABORT,'Candidate must be in the ambiguous partition'); END;
CREATE VIEW identification_counts AS
 SELECT i.*, count(s.specimen_id) AS specimen_count FROM identifications i
 LEFT JOIN specimens s USING(identification_id) GROUP BY i.identification_id;
-- Source columns constant across the retained rows are stored in the source_records
-- view definition. The build creates source_values and this view from the CSV schema.
CREATE TABLE source_columns (
  position INTEGER PRIMARY KEY, field TEXT UNIQUE NOT NULL, included_blank INTEGER NOT NULL,
  ambiguous_blank INTEGER NOT NULL, included_distinct_nonblank INTEGER NOT NULL
);
-- Optional, versioned research. No preference or approval is implied by an insert.
CREATE TABLE opinions (
  opinion_id TEXT PRIMARY KEY NOT NULL, identification_id TEXT NOT NULL REFERENCES identifications,
  researcher TEXT, as_of TEXT, accepted_scientific_name TEXT, accepted_genus TEXT, accepted_family TEXT,
  accepted_order TEXT, taxonomic_status TEXT, nature_of_change TEXT, taxonomic_authority TEXT,
  evidence_summary TEXT, confidence TEXT, review_status TEXT, scope_note TEXT,
  UNIQUE(opinion_id,identification_id)
);
CREATE TABLE opinion_specimens (
  opinion_id TEXT NOT NULL, identification_id TEXT NOT NULL, specimen_id TEXT NOT NULL,
  PRIMARY KEY(opinion_id,specimen_id),
  FOREIGN KEY(opinion_id,identification_id) REFERENCES opinions(opinion_id,identification_id),
  FOREIGN KEY(specimen_id,identification_id) REFERENCES specimens(specimen_id,identification_id)
) WITHOUT ROWID;
CREATE TABLE publications (
  reference_id TEXT PRIMARY KEY NOT NULL, citation TEXT NOT NULL, doi TEXT, url TEXT
);
CREATE TABLE opinion_references (
  opinion_id TEXT NOT NULL REFERENCES opinions, reference_id TEXT NOT NULL REFERENCES publications,
  role TEXT NOT NULL, locator TEXT, PRIMARY KEY(opinion_id,reference_id,role)
) WITHOUT ROWID;
CREATE TABLE historical_names (
  name_id TEXT PRIMARY KEY NOT NULL, opinion_id TEXT NOT NULL REFERENCES opinions,
  name TEXT NOT NULL, relationship TEXT NOT NULL, authority TEXT, note TEXT
);
CREATE TABLE name_references (
  name_id TEXT NOT NULL REFERENCES historical_names, reference_id TEXT NOT NULL REFERENCES publications,
  locator TEXT, PRIMARY KEY(name_id,reference_id)
) WITHOUT ROWID;
CREATE TABLE conflicts (
  conflict_id TEXT PRIMARY KEY NOT NULL, identification_id TEXT NOT NULL,
  opinion_a TEXT NOT NULL, opinion_b TEXT NOT NULL, disagreement TEXT NOT NULL,
  CHECK (opinion_a <> opinion_b),
  FOREIGN KEY(opinion_a,identification_id) REFERENCES opinions(opinion_id,identification_id),
  FOREIGN KEY(opinion_b,identification_id) REFERENCES opinions(opinion_id,identification_id)
);
