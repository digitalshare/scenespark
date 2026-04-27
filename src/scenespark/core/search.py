from __future__ import annotations

import hashlib
import json
import math
import sqlite3
from dataclasses import dataclass
from typing import Iterable


EMBEDDING_DIMS = 32


@dataclass(frozen=True)
class SearchResult:
    id: int
    title: str
    preview: str
    score: float
    metadata: dict


def embed_text(text: str, dims: int = EMBEDDING_DIMS) -> list[float]:
    """Deterministic local embedding used until a configured provider is wired in."""
    vector = [0.0] * dims
    tokens = [token.strip(".,!?;:()[]{}\"'").lower() for token in text.split()]
    for token in filter(None, tokens):
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        index = int.from_bytes(digest[:2], "big") % dims
        sign = 1.0 if digest[2] % 2 == 0 else -1.0
        vector[index] += sign
    norm = math.sqrt(sum(value * value for value in vector)) or 1.0
    return [value / norm for value in vector]


def cosine(left: Iterable[float], right: Iterable[float]) -> float:
    return sum(a * b for a, b in zip(left, right))


def encode_embedding(values: list[float]) -> str:
    return json.dumps(values, separators=(",", ":"))


def decode_embedding(value: str) -> list[float]:
    return [float(item) for item in json.loads(value or "[]")]


def rebuild_media_index(conn: sqlite3.Connection) -> None:
    conn.execute("DELETE FROM media_search_fts")
    rows = conn.execute(
        """
        SELECT r.*, 
               p.title AS project_title,
               s.title AS scene_title,
               c.name AS character_name,
               b.name AS background_name
        FROM managed_resources r
        LEFT JOIN projects p ON r.owner_type = 'project' AND r.owner_id = p.id
        LEFT JOIN scenes s ON r.owner_type = 'scene' AND r.owner_id = s.id
        LEFT JOIN characters c ON r.owner_type = 'character' AND r.owner_id = c.id
        LEFT JOIN background_scenes b ON r.owner_type = 'background' AND r.owner_id = b.id
        WHERE r.deleted_at IS NULL
        """
    ).fetchall()
    for row in rows:
        text = " ".join(
            str(row[key] or "")
            for key in (
                "resource_type",
                "label",
                "notes",
                "tags",
                "original_filename",
                "mime_hint",
                "owner_type",
                "source",
                "provider_metadata",
                "generation_prompt",
                "project_title",
                "scene_title",
                "character_name",
                "background_name",
            )
        )
        conn.execute("INSERT INTO media_search_fts(resource_id, text) VALUES (?, ?)", (row["id"], text))


def rebuild_script_index(conn: sqlite3.Connection) -> None:
    conn.execute("DELETE FROM script_text_chunks")
    conn.execute("DELETE FROM script_search_fts")
    rows = conn.execute(
        """
        SELECT sc.id AS scene_id,
               sc.project_id,
               se.id AS series_id,
               ep.id AS episode_id,
               sc.title AS scene_title,
               p.title AS project_title,
               se.title AS series_title,
               ep.title AS episode_title,
               sc.prompt,
               sc.narration,
               sc.dialogue,
               sc.subtitles
        FROM scenes sc
        JOIN projects p ON p.id = sc.project_id
        LEFT JOIN episodes ep ON ep.id = sc.episode_id
        LEFT JOIN series se ON se.id = ep.series_id
        WHERE sc.deleted_at IS NULL
        """
    ).fetchall()
    fields = ("project_title", "series_title", "episode_title", "scene_title", "prompt", "narration", "dialogue", "subtitles")
    for row in rows:
        for field in fields:
            text = str(row[field] or "").strip()
            if not text:
                continue
            embedding = encode_embedding(embed_text(text))
            cur = conn.execute(
                """
                INSERT INTO script_text_chunks(
                  project_id, series_id, episode_id, scene_id, field_type, text, embedding
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (row["project_id"], row["series_id"], row["episode_id"], row["scene_id"], field, text, embedding),
            )
            conn.execute("INSERT INTO script_search_fts(chunk_id, text) VALUES (?, ?)", (cur.lastrowid, text))


def search_media(conn: sqlite3.Connection, query: str, limit: int = 20) -> list[SearchResult]:
    rebuild_media_index(conn)
    sql = """
      SELECT r.*, f.rank
      FROM media_search_fts f
      JOIN managed_resources r ON r.id = f.resource_id
      WHERE media_search_fts MATCH ? AND r.deleted_at IS NULL
      ORDER BY f.rank
      LIMIT ?
    """
    rows = conn.execute(sql, (query, limit)).fetchall()
    return [
        SearchResult(
            id=row["id"],
            title=row["label"] or row["original_filename"] or f"resource-{row['id']}",
            preview=row["notes"] or row["generation_prompt"] or row["stored_path"],
            score=float(row["rank"]),
            metadata={key: row[key] for key in row.keys() if key != "rank"},
        )
        for row in rows
    ]


def search_script(conn: sqlite3.Connection, query: str, limit: int = 20) -> list[SearchResult]:
    rebuild_script_index(conn)
    query_embedding = embed_text(query)
    rows = conn.execute(
        """
        SELECT ch.*, p.title AS project_title, se.title AS series_title, ep.title AS episode_title, sc.title AS scene_title
        FROM script_text_chunks ch
        JOIN projects p ON p.id = ch.project_id
        LEFT JOIN series se ON se.id = ch.series_id
        LEFT JOIN episodes ep ON ep.id = ch.episode_id
        LEFT JOIN scenes sc ON sc.id = ch.scene_id
        WHERE ch.deleted_at IS NULL
        """
    ).fetchall()
    scored = []
    for row in rows:
        score = cosine(query_embedding, decode_embedding(row["embedding"]))
        if score > 0:
            scored.append((score, row))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [
        SearchResult(
            id=row["id"],
            title=row["scene_title"] or row["episode_title"] or row["project_title"],
            preview=row["text"],
            score=score,
            metadata={key: row[key] for key in row.keys() if key != "embedding"},
        )
        for score, row in scored[:limit]
    ]

