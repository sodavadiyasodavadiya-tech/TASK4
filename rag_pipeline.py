import os
from document_loader import load_document
from chunker import chunk_text
from vectordb import VectorStore
from embeddings import embed_texts
from llm_api import generate_answer

# bge-small dimension = 384
def build_index(file_path: str, vectordb: VectorStore):
    text = load_document(file_path)
    chunks = chunk_text(text, chunk_size=500, overlap=80)

    embeddings = embed_texts(chunks)

    metadatas = []
    for i, ch in enumerate(chunks):
        metadatas.append({
            "chunk_id": f"{os.path.basename(file_path)}_{i}",
            "source": os.path.basename(file_path),
            "text": ch
        })

    vectordb.add(embeddings, metadatas)

    return {"chunks_added": len(chunks), "source": os.path.basename(file_path)}


def answer_question(question: str, vectordb: VectorStore, top_k=6):
    q_embed = embed_texts([question])[0]

    retrieved = vectordb.hybrid_search(q_embed, question, top_k=top_k)

    context = "\n\n".join(
        [f"[Source: {r['source']}] {r['text']}" for r in retrieved]
    )

    answer = generate_answer(question, context)

    # Convert lines into clean bullet list
    lines = [line.strip("- ").strip() for line in answer.split("\n") if line.strip()]

    return {
        "question": question,
        "summary": lines[0] if lines else "",
        "points": lines[1:] if len(lines) > 1 else [],
        "sources": list({r["source"] for r in retrieved})
}
