
from app.services.embedding_service import generate_embeddings
from app.services.vector_store_service import collection


def retrieve_relevant_chunks(
    question: str,
    document_id: int,
    top_k: int = 3
):

    # Step 1: Validate the question
    if not question.strip():
        raise ValueError("Question cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    # Step 2: Get chunks belonging to this document
    document_data = collection.get(
        where={"document_id": document_id},
        include=["metadatas"]
    )

    document_count = len(document_data["ids"])

    if document_count == 0:
        return []

    # Step 3: Generate embedding for the question
    question_embedding = generate_embeddings([question])[0]

    # Step 4: Search ChromaDB
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=min(top_k, document_count),
        where={"document_id": document_id},
        include=["documents", "metadatas", "distances"]
    )

    # Step 5: Format retrieved results
    retrieved_chunks = []

    for index in range(len(results["documents"][0])):

        retrieved_chunks.append({
            "text": results["documents"][0][index],
            "metadata": results["metadatas"][0][index],
            "distance": results["distances"][0][index]
        })

    return retrieved_chunks
