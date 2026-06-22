# CookAI — AI Recipe Assistant

CookAI adalah aplikasi AI berbasis RAG (Retrieval-Augmented Generation) yang membantu pengguna menemukan resep, mendapatkan rekomendasi masakan berdasarkan bahan yang dimiliki, dan menjawab pertanyaan seputar memasak.

---

##  Daftar Isi

- [Dependency](#-dependency)
- [Cara Menjalankan](#-cara-menjalankan)
- [Screenshot](#-screenshot)

---

##  Dependency

### Backend

| Library | Versi | Fungsi |
|---|---|---|
| Python | 3.12.9 | Bahasa pemrograman utama |
| FastAPI | latest | REST API framework |
| Uvicorn | latest | ASGI server untuk FastAPI |
| LangChain | latest | Framework komponen AI (LLM, prompt, parser) |
| LangChain-Groq | latest | Integrasi Groq API dengan LangChain |
| LangGraph | latest | State machine untuk routing alur AI |
| LangSmith | latest | Monitoring dan tracing pipeline AI |
| Pinecone | latest | Vector database untuk penyimpanan embedding |
| Sentence-Transformers | latest | Model embedding `BAAI/bge-small-en-v1.5` |
| Groq | latest | LLM provider (LLaMA 3.3 70B) |
| Pandas | latest | Preprocessing dan manipulasi dataset |
| Python-dotenv | latest | Manajemen environment variables |

### Frontend

| Library | Versi | Fungsi |
|---|---|---|
| Vue.js | 3 | Framework UI |
| Vite | latest | Build tool frontend |
| Axios | latest | HTTP client untuk request ke API |
| Marked | latest | Markdown renderer untuk tampilan respon AI |

### Dataset

| Dataset | Sumber | Jumlah Data |
|---|---|---|
| RecipeNLG | [Kaggle](https://www.kaggle.com/datasets/paultimothymooney/recipenlg/data) | 8.000 resep |

---

##  Cara Menjalankan

### Prasyarat

Pastikan sudah memiliki:
- Python 3.12.9
- Node.js & npm
- Akun [Groq](https://console.groq.com) (API Key)
- Akun [Pinecone](https://app.pinecone.io) (API Key)
- Akun [LangSmith](https://smith.langchain.com) (API Key)

---

### 1. Clone Repository

```bash
git clone https://github.com/username/cookai.git
cd cookai
```

---

### 2. Setup Virtual Environment

```bash
python -m venv dep
# Windows
dep\Scripts\activate
# Mac/Linux
source dep/bin/activate
```

---

### 3. Install Dependencies Backend

```bash
pip install -r requirements.txt
```

---

### 4. Konfigurasi Environment Variables

Salin file `.env.example` menjadi `.env`:

```bash
cp .env.example .env
```

Isi `.env` dengan kredensial yang dimiliki:

```env
# Pinecone
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=cookai-recipes

# Groq
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL_NAME=llama-3.3-70b-versatile

# Embedding
EMBEDDING_MODEL=BAAI/bge-small-en-v1.5

# LangSmith
LANGSMITH_API_KEY=your_langsmith_api_key
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=cookai

# HuggingFace (opsional)
HF_TOKEN=your_hf_token

# FastAPI
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True
```

---

### 5. Setup Pinecone Index

```bash
python src/embeddings/setup_pinecone.py
```

Output yang diharapkan:
```
Index 'cookai-recipes' berhasil dibuat.
{'dimension': 384, 'total_vector_count': 0, ...}
```

---

### 6. Upload Dataset ke Pinecone

```bash
python src/embeddings/upload_recipes.py
```

Proses ini akan mengupload 8.000 resep ke Pinecone. Estimasi waktu: 60–90 menit.

Output yang diharapkan:
```
Total resep yang akan diupload: 8000
100%|████████| 80/80 [1:02:58<00:00]
Upload selesai!
{'total_vector_count': 8000}
```

---

### 7. Jalankan Backend (FastAPI)

```bash
cd cookai
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

Backend berjalan di: `http://localhost:8000`
Swagger UI: `http://localhost:8000/docs`

---

### 8. Jalankan Frontend (Vue.js)

Buka terminal baru:

```bash
cd frontend
npm install
npm run dev
```

Frontend berjalan di: `http://localhost:5173`

---

### Struktur Folder

```
cookai/
├── api/                        # Backend FastAPI
│   ├── routes/
│   │   ├── health.py           # GET /health
│   │   └── recipe.py           # POST /recipe
│   ├── dependencies.py
│   └── main.py
├── data/
│   ├── raw/                    # Dataset mentah
│   └── processed/              # Dataset hasil preprocessing
├── frontend/                   # Vue.js + Vite
│   └── src/
│       └── components/
│           └── ChatBox.vue
├── notebooks/
│   └── 01_eda.ipynb            # Eksplorasi data
├── src/
│   ├── embeddings/             # Setup & upload ke Pinecone
│   ├── graph/                  # LangGraph nodes & edges
│   ├── llm/                    # Groq client
│   ├── rag/                    # RAG chain & prompts
│   └── retriever/              # Pinecone retriever
├── tests/                      # Unit testing
├── .env.example
├── requirements.txt
└── README.md
```

---

### Arsitektur Sistem

```
User Input
    │
    ▼
FastAPI (/recipe)
    │
    ▼
LangGraph
    │
    ├── [Router Node]     → Deteksi intent (search/recommend/general)
    │
    ├── [Search Node]     → Cari resep spesifik
    ├── [Recommend Node]  → Rekomendasikan berdasarkan bahan
    └── [General Node]    → Jawab pertanyaan umum memasak
         │
         ▼
    Pinecone (Vector Search)
         │
         ▼
    Groq LLaMA 3.3 70B
         │
         ▼
    Streaming Response → Frontend Vue.js
```

---

### API Endpoints

| Method | Endpoint | Deskripsi |
|---|---|---|
| GET | `/` | Root endpoint |
| GET | `/health` | Cek status server |
| POST | `/recipe` | Tanya resep (streaming) |

**Contoh Request:**
```json
POST /recipe
{
  "question": "How do I make chocolate cake?"
}
```

**Contoh Response (SSE Stream):**
```
data: {"type": "intent", "value": "search"}
data: {"type": "chunk", "value": "Here"}
data: {"type": "chunk", "value": " is"}
...
data: {"type": "done"}
```

---

## 📸 Screenshot

### Halaman Utama

![Halaman Utama](data\raw\homepage.png)

### Pencarian Resep

![Pencarian Resep](data/raw/recep_spesifik.png)

### Rekomendasi Berdasarkan Bahan

![Rekomendasi](data/raw/recom.png)

### LangSmith Dashboard

![LangSmith](data/raw/general.png)

---

## 👨‍💻 Tech Stack

```
Backend  : Python · FastAPI · LangChain · LangGraph · LangSmith
LLM      : Groq (LLaMA 3.3 70B)
Embedding: BAAI/bge-small-en-v1.5 (384 dimensi)
Vector DB: Pinecone (cosine similarity)
Dataset  : RecipeNLG — 8.000 resep
Frontend : Vue.js 3 · Vite · Marked
```

---

## 📝 Catatan

- Pastikan server FastAPI berjalan sebelum menjalankan frontend.
- Upload dataset ke Pinecone hanya perlu dilakukan sekali.
- LangSmith tracing aktif otomatis selama `LANGCHAIN_TRACING_V2=true`.
- Model embedding di-cache lokal setelah download pertama.
