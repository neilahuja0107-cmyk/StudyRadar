import os
import json
import tempfile

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

splitter = RecursiveCharacterTextSplitter(chunk_size=1200, chunk_overlap=200)

ASPECT_QUERIES = {
    "Key Findings": "main findings, results, and core claims of the paper",
    "Methodology": "experimental setup, methodology, models used, datasets, and evaluation approach",
    "Outcomes & Metrics": "quantitative results, performance numbers, accuracy improvements, benchmark scores",
    "Limitations & Scalability": "limitations, failure cases, weaknesses, and how results change with model scale",
}


def load_and_split(file_path, paper_label):
    loader = PyPDFLoader(file_path)
    pages = loader.load()
    chunks = splitter.split_documents(pages)
    for chunk in chunks:
        chunk.metadata["paper"] = paper_label
    return chunks


def build_retrievers(saved_files):
    retrievers = []

    for label, path in saved_files:
        chunks = load_and_split(path, label)
        store = FAISS.from_documents(chunks, embeddings)
        retrievers.append((label, store.as_retriever(search_kwargs={"k": 5})))

    return retrievers


def gather_context(retrievers):
    context_blocks = []

    for label, retriever in retrievers:
        paper_sections = []
        for aspect, query in ASPECT_QUERIES.items():
            docs = retriever.invoke(query)
            joined = "\n".join(d.page_content for d in docs)[:1500]
            paper_sections.append(f"-- {aspect} --\n{joined}")

        full_paper_context = "\n\n".join(paper_sections)
        context_blocks.append(f"### {label}\n{full_paper_context}")

    return "\n\n".join(context_blocks)


SCHEMA_PROMPT = """You are a senior research analyst producing a detailed comparison of academic papers for someone who has NOT read them. Be specific and information-dense — cite actual numbers, model names, dataset names, and mechanisms from the excerpts. Avoid vague filler sentences.

You will receive labeled excerpts per paper, organized by aspect (Key Findings, Methodology, Outcomes & Metrics, Limitations & Scalability).

Return ONLY valid JSON, no markdown fences, no extra commentary, matching exactly this schema:

{
  "sources": <int>,
  "agreements": <int>,
  "contradictions": <int>,
  "takeaways": <int>,
  "summary": "<4-6 sentence summary: what each paper argues, how they relate, why disagreements matter. Include specifics from the excerpts.>",
  "agreement_points": [
    "<specific agreement across 2+ papers, naming which papers and what exactly, 1-2 sentences each>"
  ],
  "differences": [
    "<specific contradiction: which papers disagree, what each claims, and likely reason why (method/scale/task differences), 1-2 sentences each>"
  ],
  "takeaway_points": [
    "<one unique, specific insight from a single paper, 1 sentence each>"
  ],
  "matrix": {
    "papers": ["<label 1>", "<label 2>", ...],
    "rows": [
      {"aspect": "Key Findings", "values": ["<3-4 detailed sentences per paper, with specifics, numbers, and mechanisms>", "..."]},
      {"aspect": "Methodology", "values": ["...", "..."]},
      {"aspect": "Outcomes & Metrics", "values": ["...", "..."]},
      {"aspect": "Limitations & Scalability", "values": ["...", "..."]}
    ]
  }
}

Rules:
- Include 3-5 items in agreement_points, 3-5 in differences, 4-6 in takeaway_points.
- "agreements"/"contradictions"/"takeaways" must equal the length of their matching lists.
- Every matrix cell must be 3-4 full sentences, dense with real specifics (numbers, dataset names, model names, benchmark names). Never write a fragment or a single vague sentence. Never write "not mentioned" without checking the excerpts first — describe what IS discussed if the exact aspect is absent.
- Prioritize depth and specificity in the matrix especially — it is the most detailed part of the output.
"""


def extract_json(raw):
    raw = (raw or "").strip()
    if not raw:
        raise ValueError("Empty response from model")

    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lstrip().startswith("json"):
            raw = raw.lstrip()[4:]

    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError(f"No JSON object found in model output: {raw[:500]}")

    candidate = raw[start:end + 1]
    return json.loads(candidate)


def run_analysis(saved_files):
    retrievers = build_retrievers(saved_files)
    context = gather_context(retrievers)

    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.2,
        api_key=os.getenv("GROQ_API_KEY"),
        max_tokens=5500,
    )

    messages = [
        ("system", SCHEMA_PROMPT),
        ("human", f"Paper excerpts, organized by paper and aspect:\n\n{context}"),
    ]

    response = llm.invoke(messages)
    raw = response.content or ""

    try:
        return extract_json(raw)
    except (ValueError, json.JSONDecodeError) as e:
        raise RuntimeError(f"Model did not return valid JSON. Details: {e}. Raw output start: {raw[:300]}")


def save_uploads(files):
    saved = []
    tmp_dir = tempfile.mkdtemp()
    for i, file in enumerate(files):
        label = f"Paper {chr(65 + i)}"
        path = os.path.join(tmp_dir, f"{label}_{file.filename}")
        with open(path, "wb") as f:
            f.write(file.file.read())
        saved.append((label, path))
    return saved