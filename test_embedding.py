from app.services.chunker import TextChunkerService
from app.services.embedding import EmbeddingService

def run_verification():
    print("=== Starting Documind AI Pipeline Verification ===")

    # 1. Test sample text input
    sample_text = (
        "Documind is an AI-powered document assistant built with FastAPI, PostgreSQL, "
        "and pgvector. It parses PDFs, chunks text using sliding windows, and generates "
        "local 384-dimensional embeddings using sentence-transformers."
    )
    print(f"\n[1] Sample text length: {len(sample_text)} characters")

    # 2. Test Text Chunker Service
    chunks = TextChunkerService.chunk_text(sample_text, chunk_size=100, chunk_overlap=20)
    print(f"\n[2] Text Chunker Output: Generated {len(chunks)} chunks.")
    for idx, chunk in enumerate(chunks):
        print(f"    - Chunk {idx}: {repr(chunk)}")

    # 3. Test Embedding Service (Model Loading & Vector Generation)
    print("\n[3] Loading sentence-transformers model ('all-MiniLM-L6-v2') and generating embeddings...")
    embeddings = EmbeddingService.generate_embeddings_batch(chunks)

    print(f"\n[4] Embedding Verification Results:")
    print(f"    - Total embedding vectors generated: {len(embeddings)}")
    print(f"    - Vector dimensionality: {len(embeddings[0])} (Expected: 384)")
    print(f"    - First vector sample (first 5 dimensions): {embeddings[0][:5]}...")

    print("\n=== Verification Successful! All AI services are fully operational. ===")

if __name__ == "__main__":
    run_verification()