import chromadb

client = chromadb.PersistentClient(
    path="chroma_db"
)

collection = client.get_or_create_collection(
    name="documind_documents"
)


def store_embeddings(document_id: int, chunks: list[dict]):

    # Remove previous chunks for this document
    collection.delete(
        where={"document_id": document_id}
    )

    if not chunks:
        return 0

    ids = [
        f"document_{document_id}_chunk_{chunk['chunk_index']}"
        for chunk in chunks
    ]

    texts = [
        chunk["text"] for chunk in chunks
    ]

    embeddings = [
        chunk["embedding"] for chunk in chunks
    ]

    metadatas = [
        {
            "document_id": document_id,
            "chunk_index": chunk["chunk_index"]
        }
        for chunk in chunks
    ]

    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(ids)