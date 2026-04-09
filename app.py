import streamlit as st
import json
import time
from langchain_core.messages import HumanMessage, AIMessage
from agent import get_agent_executor
from utils.visualizations import (
    render_company_analysis_chart, 
    render_product_impact_chart, 
    render_growth_projection_chart, 
    render_dashboard_cards
)
from utils.reports_manager import save_report, load_reports
from utils.pdf_generator import create_sales_report_pdf

st.set_page_config(page_title="AI Sales Assistant SaaS", layout="wide", page_icon="🚀")

# ----------------- CSS STYLING -----------------
st.markdown("""
<style>
.big-title {
    font-size: 3rem;
    font-weight: 800;
    background: -webkit-linear-gradient(45deg, #4F46E5, #3B82F6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0px;
}
.subtitle {
    font-size: 1.2rem;
    color: #6B7280;
    margin-bottom: 2rem;
}
.stButton>button {
    background-color: #4F46E5;
    color: white;
    border-radius: 8px;
    padding: 0.5rem 1rem;
    font-weight: 600;
    border: none;
    transition: all 0.3s;
}
.stButton>button:hover {
    background-color: #3730A3;
    transform: translateY(-2px);
}
/* Style tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 2rem;
}
.stTabs [data-baseweb="tab"] {
    height: 3rem;
    background-color: transparent;
    border-radius: 4px 4px 0px 0px;
    color: #4B5563;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

# ----------------- SESSION STATE -----------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "agent_executor" not in st.session_state:
    st.session_state.agent_executor = get_agent_executor()
if "current_report" not in st.session_state:
    st.session_state.current_report = None

# ----------------- SIDEBAR -----------------
with st.sidebar:
    st.title("🚀 Sales AI")
    page = st.radio("Navigate", ["Dashboard", "New Analysis", "Saved Reports"])
    
    st.markdown("---")
    if st.button("Reset Session"):
        st.session_state.chat_history = []
        st.session_state.current_report = None
        st.rerun()

# ----------------- PAGES -----------------

if page == "Dashboard":
    st.markdown('<p class="big-title">AI Sales Assistant SaaS</p>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Your AI-powered Sales Intelligence Dashboard</p>', unsafe_allow_html=True)
    
    # Show metric cards if a report is generated
    if st.session_state.current_report:
        render_dashboard_cards(score="88/100", growth="High", fit="92%")
        
        tab1, tab2, tab3, tab4 = st.tabs([
            "📊 Insights & Chat",
            "📈 Growth",
            "📝 Pitch",
            "📁 Reports"
        ])
        
        with tab1:
            st.subheader("Agent Memory & Insights")
            for msg in st.session_state.chat_history:
                if isinstance(msg, HumanMessage):
                    st.chat_message("user").write(msg.content)
                else:
                    content = msg.content
                    if isinstance(content, list):
                        text_parts = [block.get("text", "") for block in content if isinstance(block, dict) and "text" in block]
                        content = "\n".join(text_parts) if text_parts else str(content)
                    st.chat_message("assistant").write(content)
                    
            # Follow-up interactive chat
            if prompt := st.chat_input("Ask a follow up question..."):
                st.session_state.chat_history.append(HumanMessage(content=prompt))
                st.chat_message("user").write(prompt)
                with st.spinner("Agent is thinking..."):
                    res = st.session_state.agent_executor.invoke({
                        "input": prompt,
                        "chat_history": st.session_state.chat_history
                    })
                    out_raw = res["output"]
                    if isinstance(out_raw, list):
                        text_parts = [b.get("text", "") for b in out_raw if isinstance(b, dict) and "text" in b]
                        out_val = "\n".join(text_parts) if text_parts else str(out_raw)
                    else:
                        out_val = str(out_raw)
                        
                    bot_msg = AIMessage(content=out_val)
                    st.session_state.chat_history.append(bot_msg)
                    st.chat_message("assistant").write(bot_msg.content)
                    
        with tab2:
            st.subheader("Projected Growth & Product Impact")
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("**Performance Impact (Before/After)**")
                # Pull dummy or parsed data from state -> for MVP we just show the chart
                render_product_impact_chart(st.session_state.current_report.get("impact", None))
            with col_b:
                st.markdown("**Company Metrics Analysis**")
                render_company_analysis_chart({"Market Position": 85, "Urgency": 70, "Budget Fit": 90, "Growth": 80})

        with tab3:
            st.subheader("Generated Sales Pitch")
            pitch_raw = st.session_state.current_report.get("pitch", "")
            if isinstance(pitch_raw, list):
                text_parts = [block.get("text", "") for block in pitch_raw if isinstance(block, dict) and "text" in block]
                pitch_text = "\n".join(text_parts) if text_parts else str(pitch_raw)
            else:
                pitch_text = str(pitch_raw)
            st.info(pitch_text)
            
            if st.button("Export to PDF", key="pdf_btn"):
                # Simplistic export for MVP
                path = create_sales_report_pdf(
                    company=st.session_state.current_report.get("company"),
                    product=st.session_state.current_report.get("product"),
                    pitch=pitch_text
                )
                with open(path, "rb") as pdf_file:
                    st.download_button("Download PDF", data=pdf_file, file_name="sales_report.pdf", mime="application/pdf")
                    
        with tab4:
            st.subheader("Report Management")
            if st.button("Save this Report"):
                save_report(
                    st.session_state.current_report.get("company"),
                    st.session_state.current_report.get("product"),
                    pitch_text,
                    {"Market Position": 85, "Fit": 90}, 
                    {"Categories": ["Efficiency"], "Before": [50], "After": [80]}
                )
                st.success("Report saved to database!")
                
    else:
        st.info("No active report. Go to 'New Analysis' to start.")

elif page == "New Analysis":
    st.markdown("## Start a New Analysis")
    with st.container():
        col1, col2 = st.columns(2)
        with col1:
            company_input = st.text_input("Target Company", placeholder="e.g., Tesla")
        with col2:
            product_input = st.text_area("Your Product Details (Paste full features, turnover, USPS here)", placeholder="e.g., AI Analytics Platform with $5M turnover, churn prediction, unified 360-view...")
            
        tone_input = st.selectbox("Pitch Tone", ["Professional", "Aggressive", "Visionary", "Friendly"])
        
        if st.button("Generate Intelligence Report", use_container_width=True):
            if not company_input or not product_input:
                st.warning("Please provide both Company and Product Details.")
            else:
                with st.spinner(f"Agent is researching {company_input}..."):
                    prompt = f"Create a {tone_input} sales pitch for selling our product to '{company_input}'. \n\nHere are our complete product details, features, and capabilities: '{product_input}'. \n\nResearch the company, find 3 of their specific pain points, map our EXACT provided product features to those pain points, and generate growth metrics based on our capabilities."
                    
                    st.session_state.chat_history.append(HumanMessage(content=prompt))
                    
                    res = st.session_state.agent_executor.invoke({
                        "input": prompt,
                        "chat_history": [] # Pass empty history for fresh analysis
                    })
                    
                    out_raw = res["output"]
                    if isinstance(out_raw, list):
                        text_parts = [b.get("text", "") for b in out_raw if isinstance(b, dict) and "text" in b]
                        output = "\n".join(text_parts) if text_parts else str(out_raw)
                    else:
                        output = str(out_raw)
                        
                    bot_msg = AIMessage(content=output)
                    st.session_state.chat_history.append(bot_msg)
                    
                    st.session_state.current_report = {
                        "company": company_input,
                        "product": product_input,
                        "pitch": output,
                        "impact": None # For a complete implementation, parse JSON here
                    }
                    st.success("Analysis complete! Go to Dashboard to view insights.")

elif page == "Saved Reports":
    st.markdown("## 📁 Saved Reports")
    reports = load_reports()
    if not reports:
        st.write("No reports saved yet.")
    else:
        for i, r in enumerate(reports):
            with st.expander(f"{r.get('company')} - {r.get('product')} ({r.get('timestamp', '')[:10]})"):
                pitch_raw = r.get('pitch', '')
                if isinstance(pitch_raw, list):
                    text_parts = [block.get("text", "") for block in pitch_raw if isinstance(block, dict) and "text" in block]
                    pitch_formatted = "\n".join(text_parts) if text_parts else str(pitch_raw)
                else:
                    pitch_formatted = str(pitch_raw)
                
                st.write("**Pitch:**")
                st.write(pitch_formatted)
