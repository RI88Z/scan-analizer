import chromadb
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter

class VectorDBManager():
    def __init__(self, db_path):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.client = chromadb.PersistentClient(path=db_path)

    def add_documents(self, documents, collection_id, chunk_size=500, overlap=50):
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )

        collection = self.client.get_or_create_collection(collection_id)

        for document in documents:
            for page_idx, page in enumerate(document.pages):
                if page.text is None:
                    continue

                chunks = text_splitter.split_text(page.text)
                for chunk_idx, chunk in enumerate(chunks):
                    chunk_id = f"{document.id}-{page_idx}-{chunk_idx}"
                    chunk_embedding = self.model.encode(chunk).tolist()

                    collection.add(
                        ids=[chunk_id],
                        embeddings=[chunk_embedding],
                        documents=[chunk],
                        metadatas=[{
                            "doc": document.id,
                            "page": page_idx,
                            "chunk": chunk_idx,
                            "chunk_length": len(chunk)
                        }]
                    )

    def search(self, query, collection_id, top_k=3):
        collection = self.client.get_collection(collection_id)

        query_embedding = self.model.encode(query).tolist()

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

        return results['documents'][0]
