from pathlib import Path
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
DB_DIR = ROOT / ".chroma"
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

def _vectorstore():
    embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)
    return Chroma(
        collection_name="smartbank_policies",
        persist_directory=str(DB_DIR),
        embedding_function=embeddings
    )

def load_file(path: Path):
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return path.read_text(encoding="utf-8", errors="ignore")

def index_policy_file(path: Path):
    text = load_file(path)
    if not text.strip():
        raise ValueError("No readable text found in the uploaded document.")
    splitter = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=120)
    chunks = splitter.split_documents([Document(page_content=text, metadata={"source": path.name})])
    _vectorstore().add_documents(chunks)
    return len(chunks)

def retrieve_policy_context(question: str, k: int = 4):
    try:
        docs = _vectorstore().similarity_search(question, k=k)
        return "\n\n".join(
            f"[Source: {d.metadata.get('source', 'policy document')}]\n{d.page_content}"
            for d in docs
        )
    except Exception:
        return ""
