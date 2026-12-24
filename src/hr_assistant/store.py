from datetime import datetime, date

from psycopg.types.json import Jsonb

from src.hr_assistant.database import get_connection


def convert_date(value):
    """Convert policy effective date into a Python date."""

    if not value:
        return None

    if isinstance(value, date):
        return value

    formats = [
        "%d %B %Y",
        "%B %d, %Y",
        "%d %b %Y"
    ]

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue

    raise ValueError(f"Unsupported effective date: {value}")


def store_policy_chunks(chunks, embeddings):
    """Store policy chunks, metadata and embeddings in PostgreSQL."""

    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings count must match.")

    query = """
        INSERT INTO policy_chunks (
            content,
            doc_name,
            section,
            office,
            employee_type,
            version,
            effective_date,
            status,
            chunk_index,
            embedding
        )
        VALUES (
            %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s::vector
        )
        ON CONFLICT (doc_name, version, chunk_index)
        DO NOTHING;
    """

    inserted_count = 0

    with get_connection() as conn:

        for chunk, embedding in zip(chunks, embeddings):

            metadata = chunk["metadata"]

            # Convert NumPy embedding into a normal Python list
            vector = embedding.tolist() if hasattr(embedding, "tolist") else embedding

            # Preserve list metadata using JSONB
            office = metadata.get("office")
            employee_type = metadata.get("employee_type")

            cursor = conn.execute(
                query,
                (
                    chunk["content"],
                    metadata["source"],
                    metadata.get("section"),
                    Jsonb(office) if office is not None else None,
                    Jsonb(employee_type) if employee_type is not None else None,
                    metadata.get("version"),
                    convert_date(metadata.get("effective_date")),
                    metadata.get("status", "active"),
                    metadata.get("chunk_index"),
                    str(vector)
                )
            )

            inserted_count += cursor.rowcount

    print(f"Total chunks received: {len(chunks)}")
    print(f"New chunks inserted: {inserted_count}")
    print(f"Skipped existing chunks: {len(chunks) - inserted_count}")
