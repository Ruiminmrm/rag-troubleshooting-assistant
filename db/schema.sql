-- Runs automatically the first time the database container starts.
CREATE EXTENSION IF NOT EXISTS vector;

-- One row per ingested file.
CREATE TABLE documents (
  id         SERIAL PRIMARY KEY,
  source     TEXT NOT NULL UNIQUE,
  doc_type   TEXT NOT NULL CHECK (doc_type IN ('doc', 'log')),
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Many chunks per document, each with its embedding.
CREATE TABLE chunks (
  id          SERIAL PRIMARY KEY,
  document_id INT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  chunk_index INT NOT NULL,
  content     TEXT NOT NULL,
  embedding   vector(384) NOT NULL,
  UNIQUE (document_id, chunk_index)
);

-- HNSW index: fast approximate nearest-neighbour search on cosine distance.
CREATE INDEX chunks_embedding_hnsw ON chunks USING hnsw (embedding vector_cosine_ops);
-- B-tree index for the JOIN / filter on document_id.
CREATE INDEX chunks_document_id ON chunks (document_id);
