
from sqlalchemy.orm import Session

from app.services.document_service import (
    fetch_document,
    change_document_status
)

from app.services.pdf_service import extract_text_from_pdf
from app.services.chunking_service import split_text_into_chunks
from app.services.embedding_service import generate_embeddings
from app.services.vector_store_service import store_embeddings


def process_document(
    db: Session,
    document_id: int,
    user_id: int
):
    document = fetch_document(db, document_id, user_id)

    try:
        # Step 1: Update document status
        change_document_status(
            db, document_id, "processing", user_id
        )

        # Step 2: Extract text from PDF
        extracted_text = extract_text_from_pdf(document.file_path)

        # Step 3: Split text into chunks
        chunks = split_text_into_chunks(extracted_text)

        if not chunks:
            raise ValueError("No text chunks generated from PDF")

        # Step 4: Extract chunk text
        chunk_texts = [
            chunk["text"] for chunk in chunks
        ]

        # Step 5: Generate embeddings
        embeddings = generate_embeddings(chunk_texts)

        if len(embeddings) != len(chunks):
            raise ValueError("Embedding count does not match chunk count")

        # Step 6: Combine chunks and embeddings
        processed_chunks = []

        for chunk, embedding in zip(chunks, embeddings):
            processed_chunks.append({
                "chunk_index": chunk["chunk_index"],
                "text": chunk["text"],
                "embedding": embedding
            })

        # Step 7: Store embeddings in ChromaDB
        stored_count = store_embeddings(
            document_id=document_id,
            chunks=processed_chunks
        )

        # Step 8: Update document status
        change_document_status(
            db, document_id, "processed", user_id
        )

        # Step 9: Return processing details
        return {
            "document_id": document_id,
            "filename": document.filename,
            "total_chunks": len(processed_chunks),
            "stored_chunks": stored_count
        }

    except Exception:
        change_document_status(
            db, document_id, "failed", user_id
        )
        raise
