
from src.hr_assistant.embeddings import (
    load_embedding_model,
    embed_query
)

from src.hr_assistant.database import get_connection


# Common employee and policy filters
FILTER_SQL = """
    status = 'active'

    AND (
        office IS NULL
        OR office = '"all"'::jsonb
        OR office = to_jsonb(%s::text)
        OR office @> jsonb_build_array(%s::text)
        OR office @> '["all"]'::jsonb
    )

    AND (
        employee_type IS NULL
        OR employee_type = '"all"'::jsonb
        OR employee_type = to_jsonb(%s::text)
        OR employee_type @> jsonb_build_array(%s::text)
        OR employee_type @> '["all"]'::jsonb
    )
"""


def format_results(rows):
    """Convert database rows into Python dictionaries."""

    results = []

    for row in rows:
        results.append({
            "id": row[0],
            "content": row[1],
            "metadata": {
                "source": row[2],
                "section": row[3],
                "office": row[4],
                "employee_type": row[5],
                "version": row[6],
                "effective_date": row[7],
                "status": row[8],
                "chunk_index": row[9]
            },
            "score": float(row[10])
        })

    return results


# 1. Semantic / vector search
def vector_search(query, model, office, employee_type, top_k=5):

    query_vector = str(embed_query(query, model))

    sql = f"""
        SELECT
            id, content, doc_name, section,
            office, employee_type, version,
            effective_date, status, chunk_index,
            1 - (embedding <=> %s::vector) AS score

        FROM policy_chunks

        WHERE {FILTER_SQL}

        ORDER BY embedding <=> %s::vector

        LIMIT %s;
    """

    with get_connection() as conn:
        rows = conn.execute(
            sql,
            (
                query_vector,
                office, office,
                employee_type, employee_type,
                query_vector,
                top_k
            )
        ).fetchall()

    return format_results(rows)


# 2. Keyword search
def keyword_search(query, office, employee_type, top_k=5):

    sql = f"""
        SELECT
            id, content, doc_name, section,
            office, employee_type, version,
            effective_date, status, chunk_index,
            ts_rank_cd(
                to_tsvector('english', content),
                plainto_tsquery('english', %s)
            ) AS score

        FROM policy_chunks

        WHERE
            {FILTER_SQL}

            AND to_tsvector('english', content)
                @@ plainto_tsquery('english', %s)

        ORDER BY score DESC

        LIMIT %s;
    """

    with get_connection() as conn:
        rows = conn.execute(
            sql,
            (
                query,
                office, office,
                employee_type, employee_type,
                query,
                top_k
            )
        ).fetchall()

    return format_results(rows)


# 3. Reciprocal Rank Fusion
def reciprocal_rank_fusion(
    vector_results,
    keyword_results,
    top_k=5,
    k=60
):

    combined = {}

    # Process vector search results
    for rank, result in enumerate(vector_results, start=1):

        chunk_id = result["id"]

        combined[chunk_id] = {
            **result,
            "rrf_score": 1 / (k + rank)
        }

    # Process keyword search results
    for rank, result in enumerate(keyword_results, start=1):

        chunk_id = result["id"]

        if chunk_id in combined:
            combined[chunk_id]["rrf_score"] += 1 / (k + rank)

        else:
            combined[chunk_id] = {
                **result,
                "rrf_score": 1 / (k + rank)
            }

    # Sort by combined score
    final_results = sorted(
        combined.values(),
        key=lambda item: item["rrf_score"],
        reverse=True
    )

    return final_results[:top_k]


# 4. Complete hybrid search
def hybrid_search(
    query,
    model,
    office,
    employee_type,
    top_k=5
):

    vector_results = vector_search(
        query, model, office, employee_type, top_k=top_k
    )

    keyword_results = keyword_search(
        query, office, employee_type, top_k=top_k
    )

    return reciprocal_rank_fusion(
        vector_results,
        keyword_results,
        top_k=top_k
    )


# 5. Test the complete retrieval pipeline
if __name__ == "__main__":

    model = load_embedding_model()

    query = "How many casual leaves do full-time employees get?"

    results = hybrid_search(
        query=query,
        model=model,
        office="Bengaluru",
        employee_type="full_time",
        top_k=5
    )

    print("\nTOP HYBRID SEARCH RESULTS")

    for result in results:

        print("\nRRF Score:", round(result["rrf_score"], 5))
        print("Source:", result["metadata"]["source"])
        print("Section:", result["metadata"]["section"])
        print("Content:", result["content"][:200])
        print("-" * 50)
