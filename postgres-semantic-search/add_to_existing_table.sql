CREATE EXTENSION IF NOT EXISTS vector;
ALTER TABLE app_emails ADD COLUMN IF NOT EXISTS embedding vector(512);
ALTER TABLE app_emails ADD COLUMN IF NOT EXISTS embedding_revision text;
ALTER TABLE app_emails ADD COLUMN IF NOT EXISTS content_sha256 text;
-- Backfill subject + newline + body with ingest.py's passage encoder.
-- Re-embed on content changes and retain your app's access filters.
CREATE INDEX CONCURRENTLY IF NOT EXISTS app_emails_embedding_hnsw
ON app_emails USING hnsw (embedding vector_cosine_ops);
-- Bind $1 to the fresh query-mode vector and $2 to its model revision.
-- Keep the distance operator directly in ORDER BY for index use.
SELECT id, subject, body
FROM app_emails
WHERE embedding IS NOT NULL AND embedding_revision = $2
ORDER BY embedding <=> $1::vector
LIMIT 5;
