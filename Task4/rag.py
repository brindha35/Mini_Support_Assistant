
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate

CHROMA_PATH = "chroma_db"


def get_vector_store():
    embeddings = OllamaEmbeddings(model="nomic-embed-text")

    return Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embeddings
    )


def ask_question(question: str):
    vector_store = get_vector_store()

    
    results = vector_store.similarity_search(question, k=3)

    context = "\n\n".join(
        document.page_content for document in results
    )

    sources = sorted(
        set(document.metadata.get("page", 0) + 1 for document in results)
    )

    prompt = ChatPromptTemplate.from_template(
        """
        You are a product support assistant.

        Answer the question ONLY using the context below.
        Do not use outside knowledge.
        If the answer is not present in the context, reply exactly:
        I don't know.

        Context:
        {context}

        Question:
        {question}

        Answer:
        """
    )

    llm = ChatOllama(
        model="llama3.2:3b",
        temperature=0
    )

    chain = prompt | llm
    response = chain.invoke({
        "context": context,
        "question": question
    })

    answer = response.content.strip()

    if "I don't know" in answer:
        return {
            "answer": "I don't know.",
            "sources": []
        }

    return {
        "answer": answer,
        "sources": sources
    }
