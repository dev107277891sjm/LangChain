"""
Vector DB (Qdrant) + RAG test.
Requires: Qdrant running (docker compose up -d), OPENAI_API_KEY in .env
"""
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ---------------------------------------------------------------------------
# 1) Check env
# ---------------------------------------------------------------------------
if not os.getenv("OPENAI_API_KEY"):
    print("Error: Set OPENAI_API_KEY in .env or environment.")
    exit(1)

QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
COLLECTION_NAME = "langchain_rag_docs"

# ---------------------------------------------------------------------------
# 2) Imports (after env check so we fail fast without API key)
# ---------------------------------------------------------------------------
import openai
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

# ---------------------------------------------------------------------------
# 3) Sample documents (in production, load from files/APIs)
# ---------------------------------------------------------------------------
SAMPLE_DOCS = [
    "LangChain is a framework for developing applications powered by language models. "
    "It enables applications that are context-aware and connect LLMs to your own data.",
    "Qdrant is a vector similarity search engine. It provides an API to store, search, "
    "and manage vectors with payload and filtering support.",
    "RAG stands for Retrieval Augmented Generation. You retrieve relevant documents "
    "from a vector store, then pass them as context to the LLM to generate answers.",
    "Docker runs applications in containers. Use 'docker compose up -d' to start "
    "services like Qdrant in the background.",
]


def _format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)


def main():
    # Embeddings and LLM
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    # Split into chunks
    documents = [Document(page_content=text, metadata={"source": "sample"}) for text in SAMPLE_DOCS]
    splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=50)
    chunks = splitter.split_documents(documents)
    print(f"Split into {len(chunks)} chunks.")

    # Connect to Qdrant and create vector store from documents
    try:
        vector_store = QdrantVectorStore.from_documents(
            chunks,
            embeddings,
            url=QDRANT_URL,
            collection_name=COLLECTION_NAME,
            prefer_grpc=False,
        )
    except Exception as e:
        print(f"Could not connect to Qdrant at {QDRANT_URL}. Is it running? (docker compose up -d)")
        print(f"Error: {e}")
        return

    retriever = vector_store.as_retriever(search_kwargs={"k": 3})

    # RAG prompt
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Answer using only the context below. If the answer is not in the context, say so."),
        ("human", "Context:\n{context}\n\nQuestion: {question}"),
    ])

    # RAG chain: question -> retrieve -> format context -> prompt + LLM
    chain = (
        {"context": retriever | _format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
    )

    # Test questions
    questions = [
        "What is LangChain?",
        "What is Qdrant used for?",
        "How do you start Qdrant with Docker?",
        "What is RAG?",
        "What is the difference between a vector store and a traditional database?",
        "Is it possible to jump for a mordern robot with a remote control?"
    ]

    print("\n--- RAG answers ---\n")
    for q in questions:
        print(f"Q: {q}")
        try:
            answer = chain.invoke(q)
            print(f"A: {answer.content}\n")
        except openai.RateLimitError as e:
            if "insufficient_quota" in str(e).lower():
                print("A: [OpenAI quota exceeded; add billing/credits.]\n")
            else:
                print(f"A: [Rate limit: {e}]\n")
        except openai.APIError as e:
            print(f"A: [API error: {e}]\n")

    print("Done. Vector store collection:", COLLECTION_NAME)


if __name__ == "__main__":
    main()
