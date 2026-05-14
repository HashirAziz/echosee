# rag/pipeline.py — FAISS-based RAG pipeline
import config
import os
import shutil

from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from src.utils.logger import get_logger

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
        self.embeddings  = OpenAIEmbeddings(
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.llm         = ChatOpenAI(
            model="gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.vectorstore = None
        self.retriever   = None
        self._load_or_build_index()
        logger.info("RAG pipeline ready.")

    # ── Index management ─────────────────────────────────────────────

    def _load_or_build_index(self):
        """Load existing FAISS index or build fresh from documents."""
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
                self._clear_index()

        self._build_index()

    def _clear_index(self):
        """Delete FAISS index from disk."""
        if os.path.exists(INDEX_PATH):
            shutil.rmtree(INDEX_PATH)
            logger.info("Old FAISS index cleared.")

    def _build_index(self):
        """
        Build FAISS index fresh from all PDFs in DOCS_PATH.
        If no PDFs exist, creates a placeholder index.
        """
        os.makedirs(DOCS_PATH, exist_ok=True)

        pdf_files = [
            f for f in os.listdir(DOCS_PATH)
            if f.endswith(".pdf")
        ]

        if not pdf_files:
            logger.warning("No PDFs found in data/documents/ — "
                           "using placeholder index.")
            docs = [Document(
                page_content="EchoSee AI system. No documents uploaded yet.",
                metadata={"source": "placeholder"}
            )]
        else:
            logger.info(f"Building index from {len(pdf_files)} PDF(s): "
                        f"{pdf_files}")
            all_docs = []
            for pdf_file in pdf_files:
                full_path = os.path.join(DOCS_PATH, pdf_file)
                try:
                    loader = PyPDFLoader(full_path)
                    pages  = loader.load()
                    all_docs.extend(pages)
                    logger.info(f"  Loaded {len(pages)} pages "
                                f"from {pdf_file}")
                except Exception as e:
                    logger.error(f"  Failed to load {pdf_file}: {e}")
            docs = all_docs

        if not docs:
            logger.error("No documents loaded — index not built.")
            return

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        chunks = splitter.split_documents(docs)
        logger.info(f"Split into {len(chunks)} chunks.")

        self.vectorstore = FAISS.from_documents(chunks, self.embeddings)
        self.vectorstore.save_local(INDEX_PATH)
        self.retriever   = self.vectorstore.as_retriever(
            search_kwargs={"k": 4}
        )
        logger.info(f"FAISS index built and saved — {len(chunks)} chunks.")

    # ── Public API ───────────────────────────────────────────────────

    def query(self, question: str) -> dict:
        """
        Run RAG query against the index.
        Returns answer string + source doc chunks + source filenames.
        """
        if not self.retriever:
            return {
                "answer" : "RAG not initialized. Upload a PDF first.",
                "docs"   : [],
                "sources": []
            }

        try:
            retrieved = self.retriever.invoke(question)
            context   = "\n\n".join(d.page_content for d in retrieved)

            chain  = RAG_PROMPT | self.llm
            result = chain.invoke({
                "context" : context,
                "question": question
            })
            answer  = result.content
            sources = list({
                d.metadata.get("source", "unknown")
                for d in retrieved
            })

            logger.info(f"RAG answered from {len(retrieved)} chunks "
                        f"| sources: {sources}")

            return {
                "answer" : answer,
                "docs"   : retrieved,
                "sources": sources
            }

        except Exception as e:
            logger.error(f"RAG query error: {e}")
            return {
                "answer" : f"RAG error: {e}",
                "docs"   : [],
                "sources": []
            }

    def add_document(self, file_path: str):
        """
        Add a new PDF to the knowledge base.
        Clears old index and rebuilds from ALL docs in DOCS_PATH.
        This ensures no stale documents remain in the index.
        """
        logger.info(f"Adding document: {file_path}")

        # Clear stale index
        self._clear_index()
        self.vectorstore = None
        self.retriever   = None

        # Rebuild from everything currently in DOCS_PATH
        # (file_path is already copied there before this is called)
        self._build_index()

        logger.info("Index rebuilt successfully with new document.")

    def list_documents(self) -> list:
        """Return list of PDF filenames currently in the docs folder."""
        if not os.path.exists(DOCS_PATH):
            return []
        return [
            f for f in os.listdir(DOCS_PATH)
            if f.endswith(".pdf")
        ]

    def delete_document(self, filename: str):
        """
        Remove a specific PDF and rebuild the index without it.
        """
        file_path = os.path.join(DOCS_PATH, filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"Deleted document: {filename}")
        self._clear_index()
        self._build_index()
        logger.info("Index rebuilt after document deletion.")