# Cloud Extraction and Reconciliation

Use at least two cloud vision models to create draft extractions. Human reviewers—not cloud models—create the final benchmark truth.

## Cloud models

Use identifiers:

```text
cloud_model_a
cloud_model_b
```

Run the same:

- Image file
- Preprocessing
- Prompt version
- JSON schema
- Temperature, preferably 0
- Output validation

## Output folder

```text
data/benchmark/v1/cloud_runs/
├── cloud_model_a/
│   ├── PAGE_ID.raw.json
│   ├── PAGE_ID.normalized.json
│   └── PAGE_ID.errors.json
├── cloud_model_b/
│   ├── PAGE_ID.raw.json
│   ├── PAGE_ID.normalized.json
│   └── PAGE_ID.errors.json
└── reconciliation/
    ├── agreement_report.csv
    ├── disagreement_report.csv
    └── review_queue.csv
```

## JSON response schema

```json
{
  "page_id": "PG_000123",
  "model_id": "cloud_model_a",
  "prompt_version": "extraction_v1",
  "page_type": "cover | index | registry_entry | blank | damaged | unknown",
  "language": "pt",
  "transcription": "full page text",
  "records": [
    {
      "record_id": "REC_000123_01",
      "record_type": "birth | marriage | death | unknown",
      "entry_no": "string or null",
      "event_date": "YYYY-MM-DD or null",
      "event_place": "string or null",
      "fields": [
        {
          "field_name": "person_full_name",
          "raw_value": "string or null",
          "normalized_value": "string or null",
          "source_span": "line or text reference",
          "confidence": 0.0,
          "status": "extracted | absent | illegible | uncertain"
        }
      ]
    }
  ],
  "page_quality": {
    "legibility": "good | fair | poor",
    "handwriting": "printed | handwritten | mixed",
    "damage": "none | minor | major",
    "has_stamp": true,
    "has_marginal_notes": true
  },
  "errors": [],
  "raw_model_response": "original cloud response"
}
```

## Reconciliation rules

| Cloud A vs Cloud B | Action |
|---|---|
| Exact agreement on all required fields | Fast human verification |
| Minor formatting difference only | Normalize, then fast verification |
| Value disagreement | Detailed human review |
| One model abstains | Detailed human review |
| Both models omit a required field | Detailed human review |
| Both models report illegible | Human confirms illegibility |
| Confidence below threshold | Detailed human review |
| Invalid JSON | Re-run once, then human review |

## Prompts

### Transcription prompt

Save as `prompts/transcription_v1.txt`:

```text
Transcreva fielmente todo o texto visível nesta imagem de registo civil.

Regras:
1. Preserve a ordem original das linhas.
2. Não corrija ortografia, nomes, datas ou abreviaturas.
3. Use [ilegível] apenas quando o texto não puder ser lido.
4. Use [danificado] para texto perdido por dano físico.
5. Não invente informação.
6. Não traduza nem normalize datas.
7. Mantenha carimbos, notas marginais e correcções visíveis.

Devolva apenas JSON válido no esquema fornecido.
```

### Extraction prompt

Save as `prompts/extraction_v1.txt`:

```text
Extraia os dados estruturados desta página de registo civil.

Regras:
1. Extraia apenas informação visível na imagem ou transcrição.
2. Não inferia dados ausentes.
3. Use null para campos ausentes.
4. Use "illegible" para texto existente mas ilegível.
5. Normalize datas para YYYY-MM-DD apenas quando o dia, mês e ano forem claros.
6. Preserve nomes próprios exactamente como escritos.
7. Separe cada registo individual.
8. Devolva confiança entre 0 e 1 para cada campo.
9. Devolva apenas JSON válido no esquema fornecido.
```

## Important rule

Never accept cloud output as ground truth without human validation. The target is 99% validated field accuracy against the source image.
