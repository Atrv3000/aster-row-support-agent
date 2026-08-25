from app.ingestion import ingest_knowledge_base


chunks = ingest_knowledge_base()

seen = {}

for chunk in chunks:
    filename = chunk.filename

    if filename not in seen:
        seen[filename] = chunk.metadata


for filename, metadata in seen.items():
    print("=" * 80)
    print(filename)

    for key, value in metadata.items():
        print(f"  {key}: {value}")