
from sentence_transformers import SentenceTransformer
from src.hr_assistant.ingestion import load_all_policies, create_chunks_with_metadata

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def load_embedding_model():
    return SentenceTransformer(MODEL_NAME)


def generate_embeddings(chunks, model):
    texts = [chunk["content"] for chunk in chunks]
    return model.encode(texts, normalize_embeddings=True, show_progress_bar=True)


def embed_query(query, model):
    return model.encode(query, normalize_embeddings=True).tolist()


if __name__ == "__main__":
    model = load_embedding_model()

    policies = load_all_policies("data/policies")
    all_chunks = [
        chunk
        for policy in policies
        for chunk in create_chunks_with_metadata(policy)
    ]

    vectors = generate_embeddings(all_chunks, model)

    print("\nTotal chunks:", len(all_chunks))
    print("Total embeddings:", len(vectors))
    print("Vector dimensions:", len(vectors[0]))
