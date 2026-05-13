# rag/pipeline.py — FAISS-based RAG pipeline
import config

from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate
from src.utils.logger import get_logger
import os

logger     = get_logger("RAG")
INDEX_PATH = "data/faiss_index"
DOCS_PATH  = "data/documents"

RAG_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a helpful AI assistant answering questions
from retrieved documents. Use ONLY the context below.
If the answer isn't in the context, say you don't know.

Context:
{context}"""),
    ("human", "{question}")
])

class RAGPipeline:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.llm        = ChatOpenAI(
            model="gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.vectorstore = None
        self.retriever   = None
        self._load_or_build_index()
        logger.info("RAG pipeline ready.")

    def _load_or_build_index(self):
        """Load existing FAISS index or build from documents."""
        if os.path.exists(INDEX_PATH):
            try:
                self.vectorstore = FAISS.load_local(
                    INDEX_PATH,
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                self.retriever = self.vectorstore.as_retriever(
                    search_kwargs={"k": 4}
                )
                logger.info("FAISS index loaded from disk.")
                return
            except Exception as e:
                logger.warning(f"Index load failed: {e} — rebuilding.")

        self._build_index()

    def _build_index(self):
        """Build FAISS index from documents folder."""
        os.makedirs(DOCS_PATH, exist_ok=True)
        pdf_files = [f for f in os.listdir(DOCS_PATH)
                     if f.endswith(".pdf")]

        if not pdf_files:
            logger.warning("No PDFs found. Add PDFs to data/documents/")
            # Create empty index with placeholder
            from langchain_core.documents import Document
            docs = [Document(page_content="EchoSee AI system placeholder.",
                             metadata={"source": "system"})]
        else:
            loader   = DirectoryLoader(DOCS_PATH, glob="**/*.pdf",
                                       loader_cls=PyPDFLoader)
            docs     = loader.load()
            logger.info(f"Loaded {len(docs)} document pages.")

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=200
        )
        chunks   = splitter.split_documents(docs)

        self.vectorstore = FAISS.from_documents(chunks, self.embeddings)
        self.vectorstore.save_local(INDEX_PATH)
        self.retriever   = self.vectorstore.as_retriever(
            search_kwargs={"k": 4}
        )
        logger.info(f"FAISS index built with {len(chunks)} chunks.")

    def query(self, question: str) -> dict:
        """Run RAG query. Returns answer + source docs."""
        if not self.retriever:
            return {"answer": "RAG not initialized.", "docs": []}

        try:
            docs    = self.retriever.invoke(question)
            context = "\n\n".join(d.page_content for d in docs)

            chain   = RAG_PROMPT | self.llm
            result  = chain.invoke({
                "context" : context,
                "question": question
            })
            answer  = result.content

            sources = [d.metadata.get("source", "unknown") for d in docs]
            logger.info(f"RAG answered from {len(docs)} docs.")

            return {"answer": answer, "docs": docs, "sources": sources}

        except Exception as e:
            logger.error(f"RAG query error: {e}")
            return {"answer": f"RAG error: {e}", "docs": []}

    def add_document(self, file_path: str):
        """Add a new PDF to the index at runtime."""
        loader  = PyPDFLoader(file_path)
        docs    = loader.load()
        splitter= RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=200
        )
        chunks  = splitter.split_documents(docs)
        self.vectorstore.add_documents(chunks)
        self.vectorstore.save_local(INDEX_PATH)
        logger.info(f"Added {len(chunks)} chunks from {file_path}")