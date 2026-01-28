# Vocalytics API Contract

## Base URL
```
Development: http://localhost:8000/api/v1
Production: https://api.vocalytics.io/api/v1
```

## Authentication (Future)
```
Authorization: Bearer <token>
```
For MVP, authentication is optional.

---

## Endpoints

### 1. Upload Audio

**POST** `/upload`

Upload a vocal audio file to start processing.

#### Request
```http
Content-Type: multipart/form-data

file: <binary audio file>
title: "My Song" (optional)
genre: "pop" (optional)
```

#### Supported Formats
- MP3 (preferred)
- WAV
- M4A/AAC
- OGG

#### Limits
- Max file size: 50MB
- Max duration: 10 minutes
- Min duration: 5 seconds

#### Response (201 Created)
```json
{
  "take_id": "uuid-string",
  "status": "processing",
  "title": "My Song",
  "duration_seconds": 184.5,
  "created_at": "2026-01-28T10:30:00Z",
  "estimated_completion": "2026-01-28T10:30:30Z"
}
```

#### Error Responses

**400 Bad Request**
```json
{
  "error": "invalid_file",
  "message": "File format not supported. Use MP3, WAV, or M4A."
}
```

**413 Payload Too Large**
```json
{
  "error": "file_too_large",
  "message": "File size exceeds 50MB limit."
}
```

---

### 2. Get Take Status

**GET** `/takes/{take_id}`

Get the current status of a vocal take.

#### Response (200 OK)
```json
{
  "take_id": "uuid-string",
  "status": "processing",
  "progress_percent": 45,
  "current_step": "extracting_units",
  "title": "My Song",
  "duration_seconds": 184.5,
  "created_at": "2026-01-28T10:30:00Z",
  "completed_at": null,
  "error": null
}
```

#### Status Values
- `uploaded` - File uploaded, waiting to process
- `processing` - Currently being analyzed
- `completed` - All processing finished
- `failed` - Error occurred

#### Steps (when processing)
1. `loading_audio`
2. `normalizing`
3. `separating_vocals` (optional)
4. `extracting_units`
5. `grouping_syllables`
6. `analyzing_stress`
7. `classifying_vowels`
8. `segmenting_lines`
9. `generating_lyrics`

---

### 3. Get VMAL Output

**GET** `/takes/{take_id}/vmal`

Get the Vocal Musical Abstraction Layer output.

#### Response (200 OK)
```json
{
  "take_id": "uuid-string",
  "vmal_version": "0.1",
  "audio_ref": "path/to/audio.wav",
  "duration_ms": 184500,
  "tempo_bpm": null,
  "key_guess": null,
  "lines": [
    {
      "line_id": "line-001",
      "t0": 0.0,
      "t1": 3450.0,
      "duration_ms": 3450,
      "confidence": 0.92,
      "syllables": [
        {
          "t0": 0.0,
          "t1": 420.0,
          "duration_ms": 420,
          "stress": 0,
          "energy": 0.34,
          "vowel_class": "open",
          "continuity": false,
          "source_units": ["unit-001", "unit-002"]
        },
        {
          "t0": 420.0,
          "t1": 890.0,
          "duration_ms": 470,
          "stress": 1,
          "energy": 0.78,
          "vowel_class": "mid",
          "continuity": false,
          "source_units": ["unit-003", "unit-004", "unit-005"]
        }
      ]
    }
  ]
}
```

#### Response (202 Accepted) - Still processing
```json
{
  "status": "processing",
  "progress_percent": 60,
  "message": "VMAL output not ready yet."
}
```

---

### 4. Get Generated Lyrics

**GET** `/takes/{take_id}/lyrics`

Get the generated lyric variants.

#### Query Parameters
- `variant` (optional): Filter by variant (A, B, C)

#### Response (200 OK)
```json
{
  "take_id": "uuid-string",
  "generated_at": "2026-01-28T10:30:25Z",
  "llm_model": "gpt-4",
  "variants": [
    {
      "variant_id": "A",
      "selected": true,
      "lyrics": [
        {
          "line_number": 1,
          "text": "Silver lanes under streetlit rain",
          "syllable_count": 7,
          "stress_pattern": [0, 1, 0, 1, 0, 1, 0],
          "confidence": 0.88
        },
        {
          "line_number": 2,
          "text": "You hum the loop I can't unmake",
          "syllable_count": 7,
          "stress_pattern": [1, 0, 1, 0, 1, 0, 1],
          "confidence": 0.85
        }
      ],
      "full_text": "Silver lanes under streetlit rain\nYou hum the loop I can't unmake...",
      "metadata": {
        "theme": "nostalgia",
        "style": "poetic"
      }
    },
    {
      "variant_id": "B",
      "selected": false,
      "lyrics": [...]
    },
    {
      "variant_id": "C",
      "selected": false,
      "lyrics": [...]
    }
  ]
}
```

---

### 5. Select Variant

**POST** `/takes/{take_id}/lyrics/select`

Select a lyric variant as the preferred one.

#### Request
```json
{
  "variant_id": "B"
}
```

#### Response (200 OK)
```json
{
  "take_id": "uuid-string",
  "selected_variant": "B",
  "message": "Variant B selected successfully."
}
```

---

### 6. Regenerate Lyrics

**POST** `/takes/{take_id}/lyrics/regenerate`

Generate new lyric variants with optional parameters.

#### Request
```json
{
  "theme": "love",
  "style": "direct",
  "count": 3,
  "temperature": 0.8
}
```

#### Parameters
- `theme` (optional): Theme for lyrics (love, loss, hope, etc.)
- `style` (optional): Writing style (poetic, direct, abstract)
- `count` (optional): Number of variants (1-5, default 3)
- `temperature` (optional): LLM temperature (0.0-1.0, default 0.7)

#### Response (202 Accepted)
```json
{
  "take_id": "uuid-string",
  "status": "regenerating",
  "estimated_completion": "2026-01-28T10:31:00Z"
}
```

---

### 7. List Takes

**GET** `/takes`

List all vocal takes (with optional filtering).

#### Query Parameters
- `status` (optional): Filter by status
- `limit` (optional): Max results (default 20, max 100)
- `offset` (optional): Pagination offset

#### Response (200 OK)
```json
{
  "takes": [
    {
      "take_id": "uuid-1",
      "status": "completed",
      "title": "My Song",
      "duration_seconds": 184.5,
      "created_at": "2026-01-28T10:30:00Z"
    }
  ],
  "total": 42,
  "limit": 20,
  "offset": 0
}
```

---

### 8. Delete Take

**DELETE** `/takes/{take_id}`

Delete a vocal take and all associated data.

#### Response (204 No Content)

---

### 9. Get Audio File

**GET** `/takes/{take_id}/audio`

Get the original or processed audio file.

#### Query Parameters
- `type` (optional): `original` (default) or `vocals` (separated)

#### Response
Binary audio file with appropriate Content-Type.

---

## WebSocket API (Real-time Updates)

**WS** `/ws/takes/{take_id}`

Subscribe to real-time processing updates.

### Messages from Server

#### Progress Update
```json
{
  "type": "progress",
  "status": "processing",
  "progress_percent": 45,
  "current_step": "extracting_units",
  "message": "Extracting vocal units from audio..."
}
```

#### Completion
```json
{
  "type": "completed",
  "take_id": "uuid-string",
  "message": "Processing completed successfully."
}
```

#### Error
```json
{
  "type": "error",
  "error": "processing_failed",
  "message": "Failed to extract vocal units."
}
```

---

## Error Response Format

All errors follow this structure:

```json
{
  "error": "error_code",
  "message": "Human-readable description",
  "details": {},
  "request_id": "req-uuid-for-debugging"
}
```

### Common Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `invalid_request` | 400 | Malformed request |
| `invalid_file` | 400 | File format/size invalid |
| `file_too_large` | 413 | File exceeds size limit |
| `not_found` | 404 | Take not found |
| `processing_failed` | 500 | Internal processing error |
| `service_unavailable` | 503 | Service temporarily unavailable |

---

## Rate Limits

- Upload: 10 requests/minute
- Other endpoints: 100 requests/minute
- WebSocket: 1 connection per take

---

## Versioning

API version is in URL path (`/api/v1/`).

Breaking changes will increment version (v2, v3, etc.).
