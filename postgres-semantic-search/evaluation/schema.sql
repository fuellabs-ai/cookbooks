CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS inbox_emails (
    id text PRIMARY KEY,
    subject text NOT NULL,
    body text NOT NULL,
    embedding vector(512) NOT NULL,
    embedding_revision text NOT NULL,
    content_sha256 text NOT NULL,
    search_document tsvector GENERATED ALWAYS AS
      (to_tsvector('english'::regconfig, subject || ' ' || body)) STORED
);
CREATE INDEX IF NOT EXISTS inbox_embedding_hnsw ON inbox_emails
  USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64);
CREATE INDEX IF NOT EXISTS inbox_search_gin ON inbox_emails USING gin (search_document);
