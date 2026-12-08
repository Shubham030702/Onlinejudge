from langchain_text_splitters import RecursiveCharacterTextSplitter
from pathlib import Path
from langchain_core.documents import Document
from app.rag.embeddings import generate_embeddings
from app.rag.retrieval import store_embeddings , get_collection

def load_documents(directory: str):
    DirectoryPath = Path(directory)
    dirs = DirectoryPath.glob("*.md")
    Documents = []
    for i in dirs:
        content = i.read_text(encoding="utf-8")
        document = Document(
            page_content=content,
            metadata={
                "source": i.name,
                "category": "algorithms"
            }
        )
        Documents.append(document)
    return Documents


def create_text_splitter():
    return RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=75,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

def split_documents(documents):
    splitter = create_text_splitter()
    chunks = splitter.split_documents(documents)
    return chunks

if __name__ == "__main__":
    documents = load_documents("app/rag/knowledgebase/cp_algorithms")
    
    chunks = split_documents(documents)

    texts = [chunk.page_content for chunk in chunks]

    embeddings = generate_embeddings(texts);

    collection = get_collection()
    store_embeddings(chunks, embeddings, collection)    


    print("Total chunks:", len(chunks))
    print("Total embeddings:", len(embeddings))
    print("Vector dimensions:", embeddings[0].shape)
    print("Stored records:", collection.count())