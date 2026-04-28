from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
import pypdf
import io
import ollama
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

app = FastAPI(title="Professional RAG Assistant")

# Load the embedding model (this happens once when the server starts)
embed_model = SentenceTransformer('all-MiniLM-L6-v2')

# Storage
pdf_data = {"chunks": [], "index": None}

class QuestionRequest(BaseModel):
    question: str

def get_chunks(text, chunk_size=600):
    # Smaller chunks are actually better for FAISS accuracy
    return [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]

@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    pdf_content = await file.read()
    pdf_reader = pypdf.PdfReader(io.BytesIO(pdf_content))
    extracted_text = "".join([page.extract_text() for page in pdf_reader.pages])
    
    chunks = get_chunks(extracted_text)
    
    # --- FAISS LOGIC START ---
    # 1. Convert chunks into math vectors (embeddings)
    embeddings = embed_model.encode(chunks)
    
    # 2. Create the FAISS Index
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(np.array(embeddings).astype('float32'))
    # --- FAISS LOGIC END ---
    
    pdf_data["chunks"] = chunks
    pdf_data["index"] = index
    
    return {"message": f"PDF processed. {len(chunks)} chunks indexed with FAISS."}

@app.post("/ask")
async def ask_question(request: QuestionRequest):
    if pdf_data["index"] is None:
        return {"answer": "Please upload a PDF first."}

    # 1. Convert the user's question into a vector
    question_embedding = embed_model.encode([request.question])
    
    # 2. Search FAISS for the 3 most similar chunks
    # D is distance (score), I is index (which chunk)
    D, I = pdf_data["index"].search(np.array(question_embedding).astype('float32'), k=3)
    
    # 3. Grab those specific chunks
    relevant_chunks = [pdf_data["chunks"][i] for i in I[0]]
    context = "\n---\n".join(relevant_chunks)

    prompt = f"Use this context to answer: {context}\n\nQuestion: {request.question}"

    try:
        response = ollama.generate(model='phi3', prompt=prompt)
        return {"answer": response['response']}
    except Exception as e:
        return {"error": str(e)}