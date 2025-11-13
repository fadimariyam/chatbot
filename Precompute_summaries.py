import os
import fitz  # PyMuPDF
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
PROJECTS_FOLDER = "Project_Files"
MODEL_NAME = "llama-3.1-8b-instant"
client = Groq(api_key=GROQ_API_KEY)

def load_pdf_text(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text

def chunk_text(text, max_words=500):
    """Split long text into smaller chunks to avoid token limits."""
    words = text.split()
    for i in range(0, len(words), max_words):
        yield " ".join(words[i:i + max_words])

def summarize_text_chunk(chunk):
    """Summarize a single chunk."""
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": f"Summarize this text briefly:\n{chunk}"}
        ]
    )
    return response.choices[0].message.content.strip()

# ------------------ Precompute summaries ------------------
for pdf_file in os.listdir(PROJECTS_FOLDER):
    if pdf_file.endswith(".pdf"):
        pdf_path = os.path.join(PROJECTS_FOLDER, pdf_file)
        summary_path = pdf_path.replace(".pdf", "_summary.txt")

        if not os.path.exists(summary_path):
            print(f"Processing {pdf_file} ...")
            text = load_pdf_text(pdf_path)

            # 1️⃣ Split into chunks and summarize individually
            chunk_summaries = []
            for chunk in chunk_text(text, max_words=500):
                chunk_summary = summarize_text_chunk(chunk)
                chunk_summaries.append(chunk_summary)

            # 2️⃣ Combine chunk summaries into one summary
            combined_summary = " ".join(chunk_summaries)

            # 3️⃣ Optional: summarize the combined summary to make it concise
            final_response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": f"Summarize this clearly:\n{combined_summary}"}
                ]
            )
            final_summary = final_response.choices[0].message.content.strip()

            # 4️⃣ Save to file
            with open(summary_path, "w", encoding="utf-8") as f:
                f.write(final_summary)

            print(f"Saved summary: {summary_path}")
        else:
            print(f"Summary already exists: {summary_path}")
