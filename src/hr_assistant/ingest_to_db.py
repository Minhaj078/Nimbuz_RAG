
from src.hr_assistant.ingestion import (
    load_all_policies,
    create_chunks_with_metadata
)

from src.hr_assistant.embeddings import (
    load_embedding_model,
    generate_embeddings
)

from src.hr_assistant.store import store_policy_chunks


def main():

    # 1. Load policy documents
    policies = load_all_policies("data/policies")

    # 2. Convert documents into chunks with metadata
    all_chunks = []

    for policy in policies:
        chunks = create_chunks_with_metadata(policy)
        all_chunks.extend(chunks)

    print("Total policy chunks:", len(all_chunks))

    # 3. Load embedding model
    model = load_embedding_model()

    # 4. Generate embeddings
    embeddings = generate_embeddings(all_chunks, model)

    print("Total embeddings:", len(embeddings))

    # 5. Store everything in PostgreSQL
    store_policy_chunks(all_chunks, embeddings)


if __name__ == "__main__":
    main()
