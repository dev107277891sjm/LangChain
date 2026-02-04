"""RAG and simple prompt chains using LangChain + Qdrant."""
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import COLLECTION_NAME, OPENAI_API_KEY, QDRANT_URL

# Sample docs used to build the vector store (same as vector_rag_test.py)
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


def get_llm():
    """Shared LLM for both simple prompt and RAG."""
    return ChatOpenAI(model="gpt-4o-mini", temperature=0)


def get_simple_chain():
    """Chain: topic -> 'Explain {topic} in simple terms' -> LLM."""
    llm = get_llm()
    prompt = ChatPromptTemplate.from_template("Explain {topic} in simple terms.")
    return prompt | llm


# Lazy-initialized RAG vector store and chain (created on first RAG request)
_rag_chain = None


def get_rag_chain():
    """Build or return cached RAG chain (Qdrant + retriever + prompt + LLM)."""
    global _rag_chain
    if _rag_chain is not None:
        return _rag_chain

    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    llm = get_llm()

    documents = [Document(page_content=text, metadata={"source": "sample"}) for text in SAMPLE_DOCS]
    splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=50)
    chunks = splitter.split_documents(documents)

    vector_store = QdrantVectorStore.from_documents(
        chunks,
        embeddings,
        url=QDRANT_URL,
        collection_name=COLLECTION_NAME,
        prefer_grpc=False,
    )
    retriever = vector_store.as_retriever(search_kwargs={"k": 3})

    prompt = ChatPromptTemplate.from_messages([
        ("system", "Answer using only the context below. If the answer is not in the context, say so."),
        ("human", "Context:\n{context}\n\nQuestion: {question}"),
    ])
    _rag_chain = (
        {"context": retriever | _format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
    )
    return _rag_chain
