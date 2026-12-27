-- Additive migration from the original Phase 1 database.
-- The seven evidence tables retain their original definitions and column names.
CREATE TABLE research_imports (
  snapshot_id TEXT PRIMARY KEY, research_date TEXT NOT NULL, version TEXT NOT NULL,
  source_sha256 TEXT NOT NULL, archive_sha256 TEXT UNIQUE NOT NULL,
  baseline_sha256 TEXT NOT NULL, manifest_json TEXT NOT NULL
) WITHOUT ROWID;

-- Map the research team's group recommendation explicitly. Neither the first
-- opinion encountered nor an alternative or a restricted opinion is a default.
CREATE TABLE research_groups (
  identification_id TEXT PRIMARY KEY REFERENCES identifications,
  opinion_id TEXT NOT NULL UNIQUE, snapshot_id TEXT NOT NULL REFERENCES research_imports,
  review_batch TEXT NOT NULL, review_team TEXT NOT NULL,
  queue_position INTEGER UNIQUE CHECK (queue_position>0), priority TEXT,
  historical_names_and_synonyms TEXT, additional_references TEXT,
  conflicting_taxonomic_opinions TEXT,
  CHECK ((queue_position IS NULL) = (priority IS NULL)),
  FOREIGN KEY (opinion_id,identification_id) REFERENCES opinions(opinion_id,identification_id)
) WITHOUT ROWID;

CREATE TABLE individual_checks (
  specimen_id TEXT PRIMARY KEY, identification_id TEXT NOT NULL,
  opinion_id TEXT NOT NULL, basis TEXT NOT NULL,
  FOREIGN KEY (specimen_id,identification_id) REFERENCES specimens(specimen_id,identification_id),
  FOREIGN KEY (opinion_id,identification_id) REFERENCES opinions(opinion_id,identification_id)
) WITHOUT ROWID;
CREATE TABLE independent_checks (
  specimen_id TEXT PRIMARY KEY, identification_id TEXT NOT NULL, opinion_id TEXT NOT NULL,
  review_date TEXT, reviewers TEXT, locator TEXT, independent_result TEXT,
  FOREIGN KEY (specimen_id,identification_id) REFERENCES specimens(specimen_id,identification_id),
  FOREIGN KEY (opinion_id,identification_id) REFERENCES opinions(opinion_id,identification_id)
) WITHOUT ROWID;
CREATE TABLE type_checks (
  specimen_id TEXT NOT NULL, identification_id TEXT NOT NULL, opinion_id TEXT NOT NULL,
  kind TEXT NOT NULL CHECK(kind IN ('Flagged holotype','Unflagged candidate','Cast annotation')),
  documented_usages TEXT, comparison TEXT, limits TEXT, reference_locators TEXT,
  PRIMARY KEY (specimen_id,kind),
  FOREIGN KEY (specimen_id,identification_id) REFERENCES specimens(specimen_id,identification_id),
  FOREIGN KEY (opinion_id,identification_id) REFERENCES opinions(opinion_id,identification_id)
) WITHOUT ROWID;

-- Explicit, attributed decisions only. An absent decision always means Pending.
-- A decision records the curator's judgement and never writes through to source data.
CREATE TABLE curator_decisions (
  opinion_id TEXT PRIMARY KEY REFERENCES opinions(opinion_id),
  decision TEXT NOT NULL CHECK (decision IN ('Approved','Declined','Deferred')),
  reviewer TEXT NOT NULL CHECK (length(trim(reviewer))>0),
  decided_on TEXT NOT NULL CHECK (date(decided_on) IS NOT NULL AND date(decided_on)=decided_on),
  notes TEXT
) WITHOUT ROWID;
CREATE INDEX opinions_by_identification ON opinions(identification_id);
CREATE INDEX checks_by_identification ON individual_checks(identification_id);
CREATE INDEX specimen_opinions_by_record ON opinion_specimens(specimen_id);
CREATE INDEX conflicts_by_identification ON conflicts(identification_id);

CREATE VIEW proposal_review AS
 SELECT o.opinion_id,o.identification_id,
   CASE WHEN EXISTS (SELECT 1 FROM opinion_specimens s WHERE s.opinion_id=o.opinion_id)
          THEN 'Specimen only'
        WHEN g.opinion_id=o.opinion_id THEN 'Group' ELSE 'Alternative' END AS opinion_scope,
   o.review_status AS research_status,coalesce(d.decision,'Pending') AS curator_decision,
   d.reviewer,d.decided_on,d.notes AS curator_notes,
   o.accepted_scientific_name AS proposed_scientific_name, o.accepted_genus AS proposed_genus,
   o.accepted_family AS proposed_family,o.accepted_order AS proposed_order,
   o.taxonomic_status,o.nature_of_change,o.taxonomic_authority,o.evidence_summary,
   o.confidence,o.scope_note,o.researcher,o.as_of
 FROM opinions o LEFT JOIN research_groups g USING(identification_id)
 LEFT JOIN curator_decisions d USING(opinion_id);

CREATE VIEW group_review AS
 SELECT i.identification_id,i.verbatimScientificName,i.higherClassification,
        i.identificationQualifier,i.museum_family,i.museum_order,i.specimen_count,
        g.opinion_id,g.review_batch,g.snapshot_id,g.queue_position,g.priority,
        r.proposed_scientific_name,r.proposed_genus,r.proposed_family,r.proposed_order,
        r.taxonomic_status,g.historical_names_and_synonyms,r.nature_of_change,
        r.taxonomic_authority,p.citation AS supporting_publication,p.doi,g.additional_references,
        r.evidence_summary,g.conflicting_taxonomic_opinions,r.confidence,r.research_status,
        r.scope_note,r.curator_decision,r.curator_notes,
        (SELECT count(*) FROM individual_checks c WHERE c.identification_id=i.identification_id) AS checked_records,
        (SELECT count(*) FROM conflicts c WHERE c.identification_id=i.identification_id) AS conflict_count,
        (SELECT count(DISTINCT s.specimen_id) FROM opinion_specimens s
         JOIN opinions o ON o.opinion_id=s.opinion_id WHERE o.identification_id=i.identification_id) AS restricted_records
 FROM identification_counts i JOIN research_groups g USING(identification_id)
 JOIN proposal_review r ON r.opinion_id=g.opinion_id
 JOIN opinion_references l ON l.opinion_id=g.opinion_id AND l.role='primary'
 JOIN publications p ON p.reference_id=l.reference_id;

CREATE VIEW curator_queue AS
 SELECT * FROM group_review WHERE queue_position IS NOT NULL ORDER BY queue_position;
CREATE VIEW specimen_exceptions AS
 SELECT s.specimen_id,e.catalogNumber,s.catalogue_url,i.verbatimScientificName,
        i.identificationQualifier,r.*
 FROM opinion_specimens m JOIN specimens s USING(specimen_id,identification_id)
 JOIN screening e USING(specimen_id) JOIN identifications i USING(identification_id)
 JOIN proposal_review r ON r.opinion_id=m.opinion_id AND r.identification_id=m.identification_id;
