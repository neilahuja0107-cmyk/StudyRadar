# StudyRadar

Upload 2-4 research papers (PDFs) and get an AI-generated comparison matrix showing where they agree, where they contradict, and their key takeaways.

## Structure

```
studyradar/
  backend/
    main.py
    pipeline.py
    requirements.txt
    .env.example
  frontend/
    app.py
    requirements.txt
```

## Setup

### 1. Backend

```
cd backend
python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and paste your Groq API key:

```
GROQ_API_KEY=your_groq_api_key_here
```

Get a free key at https://console.groq.com/keys

Run the backend:

```
uvicorn main:app --reload --port 8000
```

### 2. Frontend

Open a new terminal:

```
cd frontend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens at `http://localhost:8501`. Upload 2-4 PDFs in the sidebar and click "Analyze Papers".

## How it works

- Each uploaded PDF is loaded and split into chunks, then embedded and stored in its own FAISS index.
- An `EnsembleRetriever` pulls relevant context from every paper at once.
- The combined context is sent to Groq (Llama 3.3 70B) with a strict JSON schema prompt.
- Groq returns a structured comparison (sources, agreements, contradictions, takeaways, summary, matrix), which the frontend renders as metric cards and a comparison table.

## Notes

- First run downloads the `all-MiniLM-L6-v2` embedding model, so it needs an internet connection once.
- If the frontend and backend run on different machines, set `BACKEND_URL` as an environment variable for the frontend.
