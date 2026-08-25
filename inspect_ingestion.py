from app.ingestion import ingest_knowledge_base


chunks = ingest_knowledge_base()

print(f"Documents/chunks loaded: {len(chunks)}")
print()

for chunk in chunks[:10]:
    print("=" * 70)
    print(f"Source:   {chunk.source}")
    print(f"Metadata: {chunk.metadata}")
    print()
    print(chunk.text[:500])
    print()