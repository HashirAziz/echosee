# rag_panel.py — Shows RAG retrieved documents + upload
import streamlit as st
import os, tempfile

def render_rag_panel(shared: dict):
    st.markdown("""
    <div class="echosee-card">
        <div class="echosee-card-title">📚 RAG Knowledge Base</div>
    """, unsafe_allow_html=True)

    # Upload PDF
    st.markdown('<div style="font-size:11px; color:#6B7280; '
                'margin-bottom:8px;">ADD DOCUMENT</div>',
                unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "Upload PDF", type=["pdf"],
        key="rag_upload", label_visibility="collapsed"
    )
    if uploaded:
        tmp_path = os.path.join("data", "documents", uploaded.name)
        os.makedirs("data/documents", exist_ok=True)
        with open(tmp_path, "wb") as f:
            f.write(uploaded.read())
        try:
            from rag.pipeline import RAGPipeline
            pipeline = RAGPipeline()
            pipeline.add_document(tmp_path)
            st.success(f"✅ Added: {uploaded.name}")
            shared["rag_docs_count"] = shared.get("rag_docs_count", 0) + 1
        except Exception as e:
            st.error(f"Failed: {e}")

    st.markdown("---", unsafe_allow_html=True)

    # Retrieved docs from last query
    docs = shared.get("last_retrieved_docs", [])
    st.markdown('<div style="font-size:11px; color:#6B7280; '
                'margin-bottom:8px;">LAST RETRIEVAL</div>',
                unsafe_allow_html=True)

    if not docs:
        st.markdown(
            '<div style="text-align:center; color:#6B7280; padding:16px;">'
            'No documents retrieved yet.<br>'
            'Ask a factual question to trigger RAG.</div>',
            unsafe_allow_html=True
        )
    else:
        for i, doc in enumerate(docs[:4]):
            content = doc[:180] + "..." if len(doc) > 180 else doc
            st.markdown(f"""
            <div style="background:#1E2130;
                 border-left:3px solid #00D4B4;
                 border-radius:0 8px 8px 0;
                 padding:10px 14px; margin:6px 0;">
                <div style="font-size:10px; color:#00D4B4;
                     font-weight:600; margin-bottom:4px;">
                    CHUNK {i+1}
                </div>
                <div style="font-size:12px; color:#C0C4CC;
                     font-family:'JetBrains Mono',monospace;
                     line-height:1.5;">
                    {content}
                </div>
            </div>""", unsafe_allow_html=True)

    # Doc count
    doc_count = shared.get("rag_docs_count", 0)
    st.markdown(f"""
    <div style="margin-top:12px; text-align:center;
         font-size:11px; color:#6B7280;">
        {doc_count} document(s) in knowledge base
    </div>""", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)