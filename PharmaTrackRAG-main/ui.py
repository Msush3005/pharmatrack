import gradio as gr
import requests
import os

API_URL = "http://localhost:8000"

def upload_and_index(file_path):
    if not file_path:
        return "Please upload a PDF file."
    
    # Upload
    with open(file_path, "rb") as f:
        files = {"file": (os.path.basename(file_path), f, "application/pdf")}
        resp = requests.post(f"{API_URL}/documents/upload", files=files)
        
    if resp.status_code != 200:
        return f"Upload failed: {resp.text}"
    
    doc_id = resp.json()["document_id"]
    
    # Index
    idx_resp = requests.post(f"{API_URL}/documents/{doc_id}/index")
    if idx_resp.status_code != 200:
        return f"Indexing failed: {idx_resp.text}"
        
    return f"Successfully uploaded and indexed document!\nDocument ID: {doc_id}\nChunks indexed: {idx_resp.json().get('chunks_indexed', 0)}"

def ask_question(query):
    if not query:
        return "Please enter a query.", ""
        
    req = {"query": query, "k": 5}
    resp = requests.post(f"{API_URL}/answer", json=req)
    if resp.status_code != 200:
        return f"Error: {resp.text}", "Error"
        
    data = resp.json()
    answer = data.get("answer", "No answer generated")
    sources = "\n".join(data.get("sources", []))
    
    # Also fetch search chunks to display context
    search_resp = requests.post(f"{API_URL}/search", json=req)
    chunks_text = "No chunks found."
    if search_resp.status_code == 200:
        chunks = search_resp.json()
        chunks_text = "\n\n".join([f"[Score: {c['score']:.4f}] {c['text']}" for c in chunks])
        
    return answer, chunks_text

with gr.Blocks(title="PharmaTrackRAG") as demo:
    gr.Markdown("# PharmaTrackRAG")
    gr.Markdown("A specialized RAG system for pharmaceutical documents.")
    
    with gr.Tab("Upload & Index"):
        file_input = gr.File(label="Upload PDF Document", file_types=[".pdf"])
        upload_btn = gr.Button("Upload & Index")
        upload_out = gr.Textbox(label="Status", lines=3)
        
        upload_btn.click(upload_and_index, inputs=file_input, outputs=upload_out)
        
    with gr.Tab("Ask & Search"):
        query_input = gr.Textbox(label="Question", placeholder="e.g., What are the indications for the drug?")
        ask_btn = gr.Button("Ask")
        
        with gr.Row():
            answer_out = gr.Textbox(label="Generated Answer", lines=5)
            chunks_out = gr.Textbox(label="Retrieved Chunks (Context)", lines=10)
        
        ask_btn.click(ask_question, inputs=query_input, outputs=[answer_out, chunks_out])

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7861)
