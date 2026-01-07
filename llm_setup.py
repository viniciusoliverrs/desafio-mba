from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, SystemMessage
from langchain_openai import OpenAIEmbeddings
from langchain_postgres import PGVector
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

chat = init_chat_model("google_genai:gemini-2.5-flash-lite",temperature=0.8)
emb= OpenAIEmbeddings(model="text-embedding-3-small")

CONNECTION_STRING = "postgresql+psycopg://admin:admin123@localhost:5432/embeddings_db"
COLLECTION_NAME = "documents"

vectorstore = PGVector(
        embeddings=emb,
        collection_name=COLLECTION_NAME,
        connection=CONNECTION_STRING,
        use_jsonb=True,
    )



def semantic_search(query: str, k: int = 4):
    return vectorstore.similarity_search(query, k=k)

def query(query:str):
    rag = semantic_search(query)
    context_text = "\n\n".join([doc.page_content for doc in rag])

    messages = [
        SystemMessage(content="Você é um assistente especialista. Use APENAS as informações fornecidas em contexto."),
        HumanMessage(content="Baseado no seguinte contexto, responda à pergunta:\n\n"f"Contexto:\n{context_text}\n\nPergunta: {query}")
    ]

    response = chat.invoke(messages)

    return response.content

def load_pdf(path: str):

    loader = PyPDFLoader(path)
    pages = loader.load()
    return pages


def split_documents(pages):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100,
        separators=["\n\n", "\n", ".", " "],
    )

    chunks = splitter.split_documents(pages)

    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = i

    return chunks


def save_to_pgvector(vectorstore, docs):
    vectorstore.add_documents(docs)

def ingest_pdf(pdf_path: str):

    pages = load_pdf(pdf_path)
    chunks = split_documents(pages)

    save_to_pgvector(vectorstore, chunks)
