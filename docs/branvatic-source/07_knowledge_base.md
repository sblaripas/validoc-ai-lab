# Knowledge Base

Build the knowledge base in two layers: page-level transcription and record-level structured extraction.

## Layers

| Layer | Unit | Use case |
|---|---|---|
| Page | Full-page transcription | “What does page 12 of Nampula 1935 L1 say?” |
| Record | One registry entry | “Find the birth record for João Manuel.” |
| Book | Book-level metadata and summary | “Which books cover Maputo in 1979?” |

## Retrieval chunks

Create embeddings for:

- Full-page transcription
- Individual registry record
- Normalized person names
- Event dates and places
- Marginal notes
- Book title, city, year, and register type

Each chunk must preserve:

```json
{
  "chunk_id": "CH_000123",
  "page_id": "PG_000123",
  "record_id": "REC_000123_01",
  "book_id": "NAMPULA_1935_L1",
  "chunk_type": "record",
  "text": "raw or normalized text",
  "embedding_model": "model_name",
  "embedding_version": "v1"
}
```

## Retrieval response

Every retrieval result must return:

```json
{
  "answer": "...",
  "sources": [
    {
      "page_id": "PG_000123",
      "book_id": "NAMPULA_1935_L1",
      "page_no": 12,
      "image_path": "images/...",
      "record_id": "REC_000123_01"
    }
  ]
}
```

The LLM must cite the source page and image path. It must not answer from memory alone.

## Normalization

Normalization is separate from transcription.

| Field | Normalization rule | Example |
|---|---|---|
| Dates | Convert to `YYYY-MM-DD` only when day, month, and year are clear | `18 de Abril de 1935` to `1935-04-18` |
| Partial dates | Store known components and precision | `Abril de 1935` to `1935-04`, precision `month` |
| Names | Preserve original spelling; create normalized search form | `João Manuel` to `joao manuel` |
| Places | Preserve original spelling; map to controlled list when confident | `Nampula` to `Nampula` |
| Entry numbers | Remove leading zeros only in normalized field | `0123` to `123` |
| Sex | Map to `M`, `F`, or `unknown` | `masculino` to `M` |
| Record type | Map to fixed enum | `nascimento` to `birth` |
| Marginal notes | Preserve raw text and classify note type | `falecido` to `death_note` |

## Database ingestion flow

```text
Canonical page
  -> transcription
  -> structured extraction
  -> schema validation
  -> normalization
  -> confidence scoring
  -> knowledge-base insertion
  -> embedding creation
  -> review queue if needed
  -> human approval
  -> final database update
```

## Production ingestion rules

1. Validate image readability.
2. Run transcription.
3. Run structured extraction.
4. Validate JSON against schema.
5. Normalize dates, names, and places.
6. Assign confidence.
7. Insert into `page_transcriptions`, `records`, and `record_fields`.
8. Create retrieval chunks and embeddings.
9. Route low-confidence records to `annotation_queue`.
10. Preserve model ID, prompt version, and run ID for every result.

Never overwrite a prior extraction. Insert a new version and retain the old one for audit.
