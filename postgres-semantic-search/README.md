# Keyword search missed it. pgvector + a 140M CPU model found it.

Keep your inbox in Postgres. Add one vector column and search what the sender means, even when your query uses different words.

**HobbyLM-Embed + pgvector found a relevant email in the top five for 57 of 60 TEST queries (95%).** First result: 54/60 (90%). This is our fictional inbox test, with labels frozen before inference.

Real output from the cookbook, run on CPU against Postgres:

```text
Query: purchase arrived smashed and needs replacing
embed: 3 rows
  EMAIL-0277 | 0.721 | Item damaged on arrival
  EMAIL-0267 | 0.713 | Item damaged on arrival — follow-up
  EMAIL-0269 | 0.712 | Item damaged on arrival
full-text: 0 rows
ilike: 3 rows
  EMAIL-0041 | 2.000 | Need proof of payment
  EMAIL-0043 | 2.000 | Need proof of payment — follow-up
  EMAIL-0045 | 2.000 | Need proof of payment
```

This is the saved output of `python search.py "purchase arrived smashed and needs replacing" --method all --top-k 3 --ann`. It is TEST query Q-027. The first three vector results are in its relevant-ID key. ILIKE's receipt requests are outside that key. This example was chosen after evaluation to illustrate the difference; it was not used to tune retrieval.

## Who this is for

The developer whose app already stores support messages, email, notes, or product feedback in Postgres. Add semantic retrieval alongside the search you have. The sample is an inbox with billing, shipping, account access, bugs, and feature requests.

The only model is [HobbyLM-Embed](https://huggingface.co/harims95/hobbylm-embed-140m): 140M total parameters, 36M active excluding embeddings, English, 512-dimensional unit vectors. It runs on CPU through Sentence Transformers at revision `ea708cee107818fa0c1871eebd26d82a1e3fb1aa`, with `trust_remote_code=True`. Review the pinned repository code under your normal dependency process. Document embeddings use passage mode; search text uses query mode.

## Try the sample

### First: Use your existing Postgres + pgvector

This is the verified native path: PostgreSQL 16.16 + pgvector 0.8.1 on an Apple M4, using a fresh Python 3.12.13 environment. All SQL, ingest, search and smoke tests ran successfully on this path. The temporary Python environment was deleted afterward.

Run these commands from this folder. The first model run downloads public weights; no API key is needed.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Use your existing development Postgres connection through your normal `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, and `PGPASSWORD` environment variables, or set `DATABASE_URL`. Then run:

```bash
python ingest.py
python smoke_test.py
python search.py "purchase arrived smashed and needs replacing" --method all --top-k 3 --ann
```

`ingest.py` applies `schema.sql` to create the sample's `inbox_emails` table. An administrator may need to enable the extension once. The existing-table adaptation is below.

### Docker path: compose file parsed and image digest resolved, container not yet run by us.

Docker Compose v2 is an alternative setup. Docker was unavailable during verification, so we have not run this container.

Create a development password in your shell, resolve the local-only bind address, and start the pinned Postgres + pgvector container:

```bash
export POSTGRES_PASSWORD="$(python -c 'import secrets; print(secrets.token_urlsafe(24))')"
export PG_BIND_ADDRESS="$(python -c 'import socket; print(socket.gethostbyname("localhost"))')"
export PGHOST=localhost PGPORT=54329 PGDATABASE=inbox PGUSER=inbox
export PGPASSWORD="$POSTGRES_PASSWORD"
docker compose up -d --wait
python ingest.py
python smoke_test.py
python search.py "purchase arrived smashed and needs replacing" --method all --top-k 3 --ann
```

Compose requires the password and bind address variables. No credentials are stored in this repository. Its official `pgvector/pgvector:0.8.1-pg16` image is pinned by multiarchitecture manifest digest in `docker-compose.yml`. The database volume persists across stops. Keep the same development password when reusing that volume; generating another shell value does not change an existing database user's password.


The following output is from the verified native path above.

Real first ingest:

```text
Ingested 1000 emails; skipped 0 unchanged emails.
CPU model: ea708cee107818fa0c1871eebd26d82a1e3fb1aa; vector(512), passage mode.
```

Real repeated ingest:

```text
Ingested 0 emails; skipped 1000 unchanged emails.
CPU model: ea708cee107818fa0c1871eebd26d82a1e3fb1aa; vector(512), passage mode.
```

For your own input:

```bash
python ingest.py --input my-inbox.json --batch-size 32
python search.py "move an account to a different email" --top-k 5
python search.py "two withdrawals" --method full-text --json
python search.py "two withdrawals" --method ilike
```

Input is a JSON array of `{ "id": "MSG-1", "subject": "...", "body": "..." }` records. IDs must be unique. The fictional sample contains no real people or brands. Leave real names and private customer data out of shared examples.

## Add it to your existing table in 15 lines

Replace `app_emails` with your app's table. Apply the concurrent index statement outside a transaction block. Use your SQL driver's value binding for `$1` and `$2`; for psycopg, use `%s` value placeholders as in `sql_queries.py`.

```sql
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
```

Backfill in a background job using `common.embed_passages()`, then persist each vector with `REVISION` and `content_hash(row)` on the same row. For example, fetch a batch of rows missing embeddings, call the encoder, and use parameterized updates. Adapt `UPSERT` in `ingest.py` to your table and columns. Keep your existing tenant and authorization predicates in the lookup SQL.

When subject or body changes, clear its embedding and revision and enqueue that row for embedding again. The migration's vector column is nullable during backfill, and the lookup excludes unfinished rows. The sample importer instead detects changes by SHA-256 and model revision on every ingestion. It fetches metadata in bounded batches, skips unchanged rows, and commits each completed batch so rerunning can resume after interruption.

Load `common.encoder()` once per app worker; its CPU model is cached in process. Embed each query fresh, then pass that vector to `vector_search()` on your connection. Postgres stores the original content and vectors together. The query keeps `<=>` directly in `ORDER BY`, with `LIMIT`, so the cosine HNSW index can be used. See the [pinned pgvector documentation](https://github.com/pgvector/pgvector/tree/v0.8.1#hnsw).

On a small table, the planner can choose an exact scan. The optional `--ann` flag forces the index for this tiny fixture, matching our benchmark. Normal searches leave the planner in control. HNSW search uses `ef_search=100`; larger, filtered or multi-tenant corpora need their own recall and query-plan checks.

## How we tested

The full inbox, queries, relevant IDs and plan were SHA-256 frozen before any model or search run. The key hash is `6b704f87bd01f62fb2f03cab246c3e9d76e703a3328eca105330257f28e1c716`. All frozen files, raw rankings, timing samples and the HNSW plan are under `evaluation/`.

| Split | Method | Hit@5 | Hit@1 | Recall@10 |
|---|---|---:|---:|---:|
| DEV, 20 | Embed + pgvector | 18/20 (90%) | 16/20 (80%) | 41.50% |
| DEV, 20 | Postgres full-text | 4/20 (20%) | 4/20 (20%) | 10.00% |
| DEV, 20 | ILIKE keyword | 13/20 (65%) | 13/20 (65%) | 32.00% |
| TEST, 60 | Embed + pgvector | 57/60 (95%) | 54/60 (90%) | 44.08% |
| TEST, 60 | Postgres full-text | 7/60 (11.67%) | 7/60 (11.67%) | 5.83% |
| TEST, 60 | ILIKE keyword | 38/60 (63.33%) | 38/60 (63.33%) | 32.00% |

The headline gate was TEST Embed Hit@5 >=75%; it passed. Hit@k means at least one relevant email ID in the first k results. Recall@10 divides retrieved relevant IDs by all 20 relevant IDs per query, so its theoretical maximum here is **50%**, not 100%. No normalized recall is substituted.

All methods search the same subject and body. The vector method uses cosine distance, HNSW m=16, ef_construction=64, ef_search=100. We forced the HNSW plan for measurement and saved `EXPLAIN`; its top-ten IDs matched an exact vector scan on all evaluated queries. This does not establish index recall at larger scales.

Full-text uses a stored English `tsvector`, a GIN index, `websearch_to_tsquery('english', raw_query)`, and `ts_rank_cd`. PostgreSQL interprets ordinary unquoted query terms as conjunctions. No query rewriting, synonym dictionaries, or OR expansion were added. All 45 TEST paraphrase queries returned no full-text matches; 7 of 15 more literal controls hit. See [Postgres text-search controls](https://www.postgresql.org/docs/16/textsearch-controls.html#TEXTSEARCH-PARSING-QUERIES).

ILIKE uses an OR of literal substring matches for query keywords, ordered by the number matched and then email ID. It removes a frozen stopword list and ignores one-character tokens. Its exact SQL and tokenizer are in `sql_queries.py`; it uses no embeddings or synonym expansion. See [Postgres pattern matching](https://www.postgresql.org/docs/16/functions-matching.html#FUNCTIONS-LIKE).

Equal-weight RRF (k=60, top 50 from vector and full-text) was frozen as a diagnostic. It matched vector retrieval metrics on DEV and TEST and increased latency. The application recipe therefore includes the three standalone search methods only. The diagnostic remains reproducible under `evaluation/`.

### Query latency

Warm, single-client local measurements, five timed repeats per query after one warmup. Values below summarize the per-query medians across the 60 TEST queries. End-to-end here means query encoding plus SQL execute/fetch; connection setup, model load, HTTP, and application work are excluded. The p95 is across per-query median times, not the tail of concurrent production requests.

| Method | SQL median / p95 | Encoding + SQL median / p95 |
|---|---:|---:|
| Embed + pgvector | 0.167 / 0.208 ms | 42.78 / 45.40 ms |
| Postgres full-text | 0.188 / 0.263 ms | 0.188 / 0.263 ms |
| ILIKE keyword | 3.010 / 4.039 ms | 3.010 / 4.039 ms |

A model load took 2.21 seconds separately. Corpus embedding took 11.94 seconds and initial SQL ingestion 0.44 seconds. These are one laptop's measurements, with four Torch CPU threads and shared system load. They do not predict production latency or establish a database speed advantage.

### Data limits

The 1,000 fictional emails represent 50 authored intent families with 20 writing/context variants each. Those variants are correlated. There are 80 queries: 60 paraphrases and 20 more literal controls, split into 20 DEV and 60 TEST. Query intent families are disjoint between DEV and TEST; every family is present in the inbox. Relevant-ID sets were authored by family, without independent human annotation. Neighboring intents can still overlap in a real inbox.

The three TEST Hit@5 misses were Q-015, Q-074 and Q-078. Raw rankings are retained. The test cannot establish production accuracy, broad superiority over tuned lexical search, or performance on a different inbox.

The encoder's default context is 512 tokens. Long emails are truncated; split long messages into passages and aggregate by email ID if your corpus needs full-body coverage. Similarity is not confidence. There is no calibrated not-found threshold; vector search returns the nearest records even for unrelated queries.

### Reproduce the evaluation

Use a separate empty database; the evaluator refuses a table containing existing rows and retains the original frozen results. For the Compose setup:

```bash
docker compose exec db createdb -U inbox inbox_eval
PGDATABASE=inbox_eval python evaluation/evaluate.py --output evaluation/rerun
```

The evaluator verifies the frozen hashes, creates its schema, embeds the corpus and runs the three baselines plus the frozen RRF diagnostic. It writes new rankings and latency samples under the chosen output folder. A nonempty prior results folder is rejected. New runs can have different timing and approximate-index tie order.

## Smoke check

`smoke_test.py` runs without downloading or loading the model. It uses your configured Postgres connection, with disposable temporary fixture tables. It checks input validation, vector dimensions, cosine order, revision filtering, full-text and ILIKE queries, SQL value binding, incremental re-embedding and the indexes.

Actual output in the fresh Python 3.12 environment:

```text
...............
----------------------------------------------------------------------
Ran 15 tests in 0.028s

OK
```

`pip check` returned `No broken requirements found.` The verification also applied the 15-line existing-table migration and parsed its prepared lookup on a disposable table. Raw successful CLI output is in `evaluation/`.

## Files

- `docker-compose.yml`: digest-pinned Postgres + pgvector development database.
- `schema.sql`: vector(512), cosine HNSW index, generated tsvector and GIN index.
- `common.py`: pinned CPU encoder, content hashes and environment-based connection.
- `ingest.py`: bounded batches, upserts and unchanged-content skipping.
- `search.py`, `sql_queries.py`: query-mode vectors, parameterized top-k SQL and lexical baselines.
- `add_to_existing_table.sql`: the 15-line migration and lookup.
- `requirements.txt`, `smoke_test.py`: pinned dependencies and model-free checks.
- `samples/emails.json`: fictional inbox.
- `evaluation/`: frozen data, answer key, metrics, raw rankings, timing samples and reproduction scripts.

Stop the development database with `docker compose down`. Its volume retains the sample data. After local verification you can delete your temporary `.venv` to recover disk space.
