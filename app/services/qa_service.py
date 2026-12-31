
from app.services.retrieval_service import retrieve_relevant_chunks
from app.services.llm_service import generate_answer
from app.services.document_service import fetch_document


def answer_document_question(
    db,
    question: str,
    document_id: int,
    user_id: int,
    top_k: int = 3
):
    # Step 1: Validate the question
    if not question or not question.strip():
        raise ValueError("Question cannot be empty")

    # Step 2: Verify document ownership
    fetch_document(
        db=db,
        document_id=document_id,
        user_id=user_id
    )

    # Step 3: Retrieve relevant chunks from ChromaDB
    retrieved_chunks = retrieve_relevant_chunks(
        question=question,
        document_id=document_id,
        top_k=top_k
    )

    # Step 4: Check whether relevant information exists
    if not retrieved_chunks:
        raise ValueError(
            "No relevant document content found. "
            "Please process the document first."
        )

    # Step 5: Combine retrieved chunks into context
    context = "\n\n".join(
        chunk["text"] for chunk in retrieved_chunks
    )

    # Step 6: Generate answer using Gemini
    answer = generate_answer(
        question=question,
        context=context
    )

    # Step 7: Return answer and retrieved sources
    return {
        "document_id": document_id,
        "question": question,
        "answer": answer,
        "sources": [
            {
                "chunk_index": chunk["metadata"]["chunk_index"],
                "text": chunk["text"],
                "distance": chunk["distance"]
            }
            for chunk in retrieved_chunks
        ]
    }
