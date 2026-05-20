# rag_panel.py
import streamlit as st
import os

def render_rag_panel(shared: dict):
    st.markdown("""
    <div class="echosee-card">
        <div class="echosee-card-title">📚 RAG Knowledge Base</div>
    """, unsafe_allow_html=True)

    docs_path = "data/documents"
    os.makedirs(docs_path, exist_ok=True)
    existing_pdfs = [f for f in os.listdir(docs_path) if f.endswith(".pdf")]

    # ── Show indexed documents ────────────────────────────────────────
    if existing_pdfs:
        st.markdown('<div style="font-size:12px; color:#7C6B9E; '
                    'margin-bottom:8px;">INDEXED DOCUMENTS</div>',
                    unsafe_allow_html=True)
        for pdf in existing_pdfs:
            st.markdown(f"""
            <div style="background:rgba(155,109,255,0.08);
                 border:1px solid rgba(155,109,255,0.20);
                 border-radius:8px; padding:8px 14px;
                 margin:4px 0; font-size:13px;
                 display:flex; justify-content:space-between;">
                <span>📄 {pdf}</span>
                <span style="color:#4ADE80; font-size:11px;">✓ indexed</span>
            </div>""", unsafe_allow_html=True)
        shared["rag_docs_count"] = len(existing_pdfs)
    else:
        st.markdown(
            '<div style="text-align:center; color:#6B7280; padding:12px;">'
            'No documents indexed yet.</div>',
            unsafe_allow_html=True
        )

    st.markdown("---")

    # ── Upload new PDF ────────────────────────────────────────────────
    st.markdown('<div style="font-size:12px; color:#7C6B9E; '
                'margin-bottom:8px;">ADD NEW DOCUMENT</div>',
                unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "Upload PDF", type=["pdf"],
        key="rag_upload",
        label_visibility="collapsed"
    )

    if uploaded is not None:
        # Only process if this file hasn't been indexed yet this session
        processed_key = f"rag_processed_{uploaded.name}_{uploaded.size}"
        if not st.session_state.get(processed_key, False):
            save_path = os.path.join(docs_path, uploaded.name)
            with open(save_path, "wb") as f:
                f.write(uploaded.read())

            with st.spinner(f"Indexing {uploaded.name}... please wait"):
                try:
                    from rag.pipeline import RAGPipeline
                    pipeline = RAGPipeline()
                    pipeline.add_document(save_path)
                    st.session_state[processed_key] = True
                    shared["rag_docs_count"] = len(
                        [f for f in os.listdir(docs_path)
                         if f.endswith(".pdf")]
                    )
                    st.success(f"✅ Indexed: {uploaded.name}")
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to index: {e}")
        else:
            st.info(f"✅ Already indexed: {uploaded.name}")

    st.markdown("---")

    # ── Delete document ───────────────────────────────────────────────
    if existing_pdfs:
        st.markdown('<div style="font-size:12px; color:#7C6B9E; '
                    'margin-bottom:8px;">REMOVE DOCUMENT</div>',
                    unsafe_allow_html=True)
        to_delete = st.selectbox(
            "Select to remove",
            ["-- select --"] + existing_pdfs,
            key="rag_delete_select",
            label_visibility="collapsed"
        )
        if st.button("🗑 Remove & Rebuild Index", key="btn_delete_doc"):
            if to_delete != "-- select --":
                with st.spinner(f"Removing {to_delete}..."):
                    try:
                        from rag.pipeline import RAGPipeline
                        pipeline = RAGPipeline()
                        pipeline.delete_document(to_delete)
                        # Clear processed flag so it can be re-uploaded
                        for k in list(st.session_state.keys()):
                            if to_delete in k and k.startswith("rag_processed_"):
                                del st.session_state[k]
                        st.success(f"✅ Removed: {to_delete}")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Delete failed: {e}")

    st.markdown("---")

    # ── Last retrieval results ────────────────────────────────────────
    docs = shared.get("last_retrieved_docs", [])
    st.markdown('<div style="font-size:12px; color:#7C6B9E; '
                'margin-bottom:8px;">LAST RETRIEVAL</div>',
                unsafe_allow_html=True)

    if not docs:
        st.markdown(
            '<div style="text-align:center; color:#6B7280; padding:16px;">'
            'No documents retrieved yet.<br>'
            '<span style="font-size:12px;">Ask a factual question '
            'to trigger RAG retrieval.</span></div>',
            unsafe_allow_html=True
        )
    else:
        for i, doc in enumerate(docs[:4]):
            content = doc[:220] + "..." if len(doc) > 220 else doc
            st.markdown(f"""
            <div style="background:rgba(192,132,252,0.06);
                 border-left:3px solid #C084FC;
                 border-radius:0 10px 10px 0;
                 padding:10px 14px; margin:6px 0;">
                <div style="font-size:10px; color:#C084FC;
                     font-weight:700; margin-bottom:5px;
                     letter-spacing:1px;">
                    CHUNK {i+1}
                </div>
                <div style="font-size:12px; color:#C0C4CC;
                     font-family:'JetBrains Mono',monospace;
                     line-height:1.6;">
                    {content}
                </div>
            </div>""", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)