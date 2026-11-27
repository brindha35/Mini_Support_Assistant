
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

PDF_PATH = "data/product_manual.pdf"
CHROMA_PATH = "chroma_db"


def create_vector_store():
    
    loader = PyPDFLoader(PDF_PATH)
    documents = loader.load()

    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=512,
        chunk_overlap=50
    )
    chunks = text_splitter.split_documents(documents)

    
    embeddings = OllamaEmbeddings(model="nomic-embed-text")

    
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_PATH
    )

    return vector_store
