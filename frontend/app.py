import streamlit as st
import requests
import os

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="StudyRadar", layout="wide")

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(
            135deg,
            #eef2ff,
            #ede9fe,
            #f8fafc
        );
    }
    #MainMenu, footer, header { display: none; }
    .empty-state{
        background: rgba(255,255,255,.72);
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
    }
    .app-header {
        background: linear-gradient(135deg, #1e1b4b, #4f46e5, #7c3aed);
        padding: 1.5rem 2rem;
        border-radius: 20px;
        box-shadow: 0 12px 40px rgba(79,70,229,0.35);
        margin-bottom: 2rem;
        border: 1px solid rgba(255,255,255,0.08);
    }
    .app-title { font-size: 2.2rem; font-weight: 800; color: white; margin: 0; }
    .app-subtitle { color: rgba(255,255,255,0.85); font-size: 1rem; margin-top: 4px; }

    .metric-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1.5rem; margin-bottom: 2rem; }
    .metric-card {
        padding: 1.5rem 1rem;
        border-radius: 20px;
        text-align: center;
        transition: 0.3s;
        border: 1px solid rgba(255,255,255,0.3);
        box-shadow: 0 4px 12px rgba(0,0,0,0.04);
        position: relative;
        overflow: hidden;
    }
    .metric-card:hover { transform: translateY(-6px); box-shadow: 0 20px 40px rgba(0,0,0,0.08); }
    .card-blue { background: linear-gradient(135deg, #e0e7ff, #c7d2fe); border-bottom: 4px solid #4f46e5; }
    .card-green { background: linear-gradient(135deg, #d1fae5, #a7f3d0); border-bottom: 4px solid #059669; }
    .card-orange { background: linear-gradient(135deg, #fef3c7, #fde68a); border-bottom: 4px solid #d97706; }
    .card-purple { background: linear-gradient(135deg, #ede9fe, #c4b5fd); border-bottom: 4px solid #7c3aed; }

    .metric-value { font-size: 2.6rem; font-weight: 800; color: #0f172a; }
    .metric-label { font-size: 0.9rem; color: #334155; font-weight: 600; }
    .metric-desc { font-size: 0.75rem; color: #475569; margin-top: 0.2rem; }

    .content-card {
        background: white;
        padding: 1.8rem;
        border-radius: 20px;
        border: 1px solid #e0e7ff;
        border-left: 6px solid #4f46e5;
        box-shadow: 0 8px 30px rgba(79,70,229,0.04);
        margin-bottom: 1.5rem;
    }
    .content-card:hover { box-shadow: 0 12px 40px rgba(79,70,229,0.08); }
    .content-card h3 { color: #1e1b4b; font-weight: 700; margin-top: 0; }
    .content-card p { color: #334155; line-height: 1.8; }

    [data-testid="stFileUploader"] button {
        background: white !important;
        color: #4f46e5 !important;
        border: 2px solid #4f46e5 !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }

    [data-testid="stFileUploader"] button:hover{
        background:#4f46e5 !important;
        color:white !important;
    }
    [data-testid="stFileUploader"] {
        background: linear-gradient(135deg, #e0e7ff, #ede9fe) !important;
        border: 2px dashed #818cf8 !important;
        border-radius: 16px !important;
        padding: 0.5rem !important;
        transition: 0.3s ease !important;
    }
    [data-testid="stFileUploader"]:hover {
        background: linear-gradient(135deg, #c7d2fe, #c4b5fd) !important;
        border-color: #4f46e5 !important;
        box-shadow: 0 8px 30px rgba(79,70,229,0.2) !important;
    }
    [data-testid="stFileUploaderDropzone"] {
        background: linear-gradient(135deg, #dbeafe, #e0e7ff) !important;
        border-radius: 12px !important;
        padding: 1.5rem !important;
        border: 1px dashed #4f46e5 !important;
        transition: 0.3s !important;
    }
    [data-testid="stFileUploaderDropzone"]:hover {
        background: linear-gradient(135deg, #bfdbfe, #c7d2fe) !important;
    }
    [data-testid="stFileUploaderDropzone"] * {
        color: #1e1b4b !important;
        font-weight: 600 !important;
    }
    [data-testid="stFileUploaderDropzone"] p {
        color: #1e1b4b !important;
        font-weight: 600 !important;
    }
    [data-testid="stFileUploaderDropzone"] span {
        color: #1e1b4b !important;
        font-weight: 600 !important;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a, #1e1b4b) !important;
        border-right: 1px solid #334155;
        padding: 1.5rem 0.5rem !important;
        box-shadow: 4px 0 20px rgba(0,0,0,0.2);
    }
    [data-testid="stSidebar"] * { color: #e2e8f0 !important; }
    [data-testid="stSidebar"] .stFileUploader label { color: #94a3b8 !important; }
    [data-testid="stSidebar"] .stSuccess { background: rgba(34,197,94,0.15); color: #4ade80; }
    [data-testid="stSidebar"] .stWarning { background: rgba(234,179,8,0.15); color: #fde047; }
    [data-testid="stSidebar"] .stInfo { background: rgba(79,70,229,0.15); color: #818cf8; }

    .file-tag {
        background: rgba(255,255,255,0.06);
        padding: 0.4rem 0.7rem;
        border-radius: 10px;
        border: 1px solid rgba(255,255,255,0.06);
        font-size: 0.85rem;
        margin-bottom: 0.4rem;
        display: flex;
        justify-content: space-between;
        color: #e2e8f0;
    }
    .status-badge { color: #34d399; font-weight: 600; }

    .empty-state {
        background: white;
        border-radius: 24px;
        border: 2px dashed #c7d2fe;
        padding: 4rem 2rem;
        text-align: center;
        margin-top: 1rem;
        box-shadow: 0 8px 30px rgba(79,70,229,0.04);
        transition: 0.2s;
    }
    .empty-state:hover { border-color: #818cf8; box-shadow: 0 12px 40px rgba(79,70,229,0.08); }
    .empty-state .icon { font-size: 4.5rem; display: block; margin-bottom: 0.5rem; }
    .empty-state h2 { color: #1e1b4b; font-weight: 700; }
    .empty-state p { color: #475569; max-width: 450px; margin: 0 auto 1rem auto; }

    .pill {
        display: inline-block;
        background: linear-gradient(135deg, #e0e7ff, #ede9fe);
        color: #4f46e5;
        padding: 0.3rem 1.4rem;
        border-radius: 40px;
        font-weight: 600;
        font-size: 0.8rem;
        margin: 0 0.3rem;
        border: 1px solid rgba(79,70,229,0.1);
    }
    .pill-success { background: #d1fae5; color: #065f46; border-color: #a7f3d0; }
    .pill-purple { background: #ede9fe; color: #6d28d9; border-color: #c4b5fd; }

    .custom-divider {
        margin: 2rem 0;
        border: 0;
        height: 2px;
        background: linear-gradient(90deg, transparent, #818cf8, #7c3aed, transparent);
        border-radius: 10px;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: white;
        padding: 0.3rem;
        border-radius: 50px;
        border: 1px solid #e0e7ff;
    }
    [role="tab"], [role="tab"] * {
        color: #1e1b4b !important;
        font-weight: 700 !important;
    }
    [role="tab"] {
        border-radius: 40px !important;
        padding: 0.4rem 1.5rem !important;
        font-size: 0.9rem !important;
        background: transparent !important;
    }
    [role="tab"][aria-selected="true"], [role="tab"][aria-selected="true"] * {
        color: white !important;
    }
    [role="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, #4f46e5, #7c3aed) !important;
        box-shadow: 0 4px 12px rgba(79,70,229,0.3);
    }
</style>
""", unsafe_allow_html=True)

if "result" not in st.session_state:
    st.session_state.result = None

with st.sidebar:
    st.markdown("### 📂 Upload Papers")
    st.caption("Upload 2-4 research papers")
    files = st.file_uploader("Choose files", type=["pdf"], accept_multiple_files=True, label_visibility="collapsed")

    if files:
        st.divider()
        st.markdown("#### 📄 Files")
        for f in files:
            st.markdown(f'<div class="file-tag"><span>📘 {f.name[:18]}...</span><span class="status-badge">✅</span></div>', unsafe_allow_html=True)
        if len(files) >= 2:
            st.success(f"✅ {len(files)} files ready")
            if st.button("🔍 Analyze Papers", use_container_width=True):
                with st.spinner("Reading papers and comparing them..."):
                    try:
                        upload_payload = [("files", (f.name, f.getvalue(), "application/pdf")) for f in files]
                        response = requests.post(f"{BACKEND_URL}/analyze", files=upload_payload, timeout=300)
                        if response.status_code == 200:
                            st.session_state.result = response.json()
                        else:
                            st.error(response.json().get("detail", "Something went wrong"))
                    except Exception as e:
                        st.error(f"Could not reach backend: {e}")
        else:
            st.warning(f"⚠️ Upload {2 - len(files)} more")
    else:
        st.info("Drop PDFs here")
        st.session_state.result = None

st.markdown("""
<div class="app-header">
    <div class="app-title">🔬 StudyRadar</div>
    <div class="app-subtitle">Compare, contrast, and synthesize research papers instantly.</div>
</div>
""", unsafe_allow_html=True)

result = st.session_state.result

if result:
    st.markdown('<div class="metric-grid">', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="metric-card card-blue"><div class="metric-value">{result["sources"]}</div><div class="metric-label">📄 Sources</div><div class="metric-desc">Papers analyzed</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card card-green"><div class="metric-value">{result["agreements"]}</div><div class="metric-label">🤝 Agreements</div><div class="metric-desc">Points of consensus</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card card-orange"><div class="metric-value">{result["contradictions"]}</div><div class="metric-label">⚡ Contradictions</div><div class="metric-desc">Conflicting claims</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="metric-card card-purple"><div class="metric-value">{result["takeaways"]}</div><div class="metric-label">📈 Takeaways</div><div class="metric-desc">Unique insights</div></div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["📊 Overview", "📋 Matrix"])
    with tab1:
        agreements_html = "".join([f"<li style='margin-bottom:0.5rem;'>{a}</li>" for a in result.get("agreement_points", [])])
        diffs_html = "".join([f"<li style='margin-bottom:0.5rem;'>{d}</li>" for d in result.get("differences", [])])
        takeaways_html = "".join([f"<li style='margin-bottom:0.5rem;'>{t}</li>" for t in result.get("takeaway_points", [])])

        summary_block = f"<div class='content-card'><h3>🤖 AI-Generated Summary</h3><p>{result['summary']}</p></div>"
        agreements_block = f"<div class='content-card'><h3>🤝 Agreements</h3><ul style='color:#334155;line-height:1.7;padding-left:1.2rem;'>{agreements_html}</ul></div>"
        diffs_block = f"<div class='content-card'><h3>⚡ Key Differences</h3><ul style='color:#334155;line-height:1.7;padding-left:1.2rem;'>{diffs_html}</ul></div>"
        takeaways_block = f"<div class='content-card'><h3>📈 Unique Takeaways</h3><ul style='color:#334155;line-height:1.7;padding-left:1.2rem;'>{takeaways_html}</ul></div>"

        st.markdown(summary_block, unsafe_allow_html=True)
        st.markdown(agreements_block, unsafe_allow_html=True)
        st.markdown(diffs_block, unsafe_allow_html=True)
        st.markdown(takeaways_block, unsafe_allow_html=True)
    with tab2:
        matrix = result["matrix"]
        header_cells = "".join([f"<th style='padding:12px;text-align:left;background:#1e1b4b;color:white;'>{p}</th>" for p in matrix["papers"]])
        rows_html = ""
        for row in matrix["rows"]:
            value_cells = "".join([f"<td style='padding:12px;vertical-align:top;border-bottom:1px solid #e0e7ff;color:#334155;line-height:1.6;'>{v}</td>" for v in row["values"]])
            rows_html += f"<tr><td style='padding:12px;vertical-align:top;font-weight:700;color:#4f46e5;border-bottom:1px solid #e0e7ff;white-space:nowrap;'>{row['aspect']}</td>{value_cells}</tr>"

        table_html = f"<table style='width:100%;border-collapse:collapse;table-layout:fixed;'><thead><tr><th style='padding:12px;text-align:left;background:#1e1b4b;color:white;width:140px;'>Aspect</th>{header_cells}</tr></thead><tbody>{rows_html}</tbody></table>"
        full_block = f"<div class='content-card'><h3>📋 Comparison Matrix</h3><div style='overflow-x:auto;'>{table_html}</div></div>"
        st.markdown(full_block, unsafe_allow_html=True)

else:
    st.markdown("""
    <div class="empty-state">
        <span class="icon">📚</span>
        <h2>Upload Research Papers</h2>
        <p>Upload 2-4 PDFs to generate a comparison matrix highlighting agreements and contradictions.</p>
        <div>
            <span class="pill">📄 PDF</span>
            <span class="pill pill-success">🔍 Max 4 papers</span>
            <span class="pill pill-purple">🧠 AI-Powered</span>
        </div>
        <p style="margin-top:2.5rem;font-size:1.5rem;color:#94a3b8;">👈 Upload files via the sidebar</p>
    </div>
    """, unsafe_allow_html=True)