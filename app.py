import os
import streamlit as ui
from datetime import datetime
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables from .env file
load_dotenv()

# Initialize the Gemini Client
try:
    client = genai.Client()
except Exception as e:
    ui.error(f"Failed to initialize Gemini Client: {e}")

# Page configuration
ui.set_page_config(
    page_title="RefactorAI Hub",
    page_icon="⚡",
    layout="wide"
)

# Initialize Session State for tracking history records if it doesn't exist yet
if "review_history" not in ui.session_state:
    ui.session_state.review_history = []

# Global Background Image Layout CSS
background_image_url = "https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?q=80&w=1920&auto=format&fit=crop"

ui.markdown(f"""
    <style>
    /* Premium background with dark overlay for readability */
    .stApp {{
        background: linear-gradient(rgba(14, 17, 23, 0.9), rgba(14, 17, 23, 0.98)), 
                    url("{background_image_url}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    
    /* Elegant welcome card design */
    .welcome-card {{
        background: rgba(22, 27, 34, 0.75);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 2.5rem;
        margin-top: 1rem;
    }}
    
    /* Glowing title */
    .main-title {{
        font-size: 3.5rem !important;
        font-weight: 800 !important;
        background: linear-gradient(90deg, #ff4b4b, #ffccd5);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }}
    
    /* Custom monospaced input field text styles */
    .stTextArea textarea {{
        background-color: rgba(22, 27, 34, 0.8) !important;
        color: #c9d1d9 !important;
        border: 1px solid #30363d !important;
        font-family: 'Fira Code', monospace !important;
    }}
    
    /* Custom history indicator logs styling */
    .history-card {{
        background-color: rgba(22, 27, 34, 0.6);
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 1.2rem;
        margin-bottom: 1rem;
    }}
    </style>
""", unsafe_allow_html=True)

# --- SIDEBAR NAVIGATION HUB ---
with ui.sidebar:
    ui.markdown("## ⚡ Navigation Hub")
    page = ui.radio(
        "Go To Page:",
        ["📊 Dashboard Hub", "💻 AI Code Reviewer", "📜 History Log"]
    )
    ui.divider()
    ui.caption(f"Total Records Cached: {len(ui.session_state.review_history)}")

# --- PAGE 1: DASHBOARD HUB ---
if page == "📊 Dashboard Hub":
    ui.markdown('<div class="welcome-card">', unsafe_allow_html=True)
    ui.markdown('<h1 class="main-title">⚡ Welcome to RefactorAI</h1>', unsafe_allow_html=True)
    ui.markdown("### Your Next-Gen Intelligent Developer Suite")
    ui.markdown("Use the navigation menu inside the sidebar panel on the left to seamlessly hop between performance hubs.")
    ui.markdown('</div>', unsafe_allow_html=True)

    ui.markdown("<br>", unsafe_allow_html=True)

    c1, c2 = ui.columns(2)
    with c1:
        with ui.container(border=True):
            ui.subheader("💻 AI Code Reviewer")
            ui.write("Drop messy script snippets or edge-case anomalies to receive structured architecture critiques from our LLM engine.")
    with c2:
        with ui.container(border=True):
            ui.subheader("📜 History Log")
            ui.write("Review all previously stored analytical reports and source code submissions from this active session.")

# --- PAGE 2: AI CODE REVIEWER ---
elif page == "💻 AI Code Reviewer":
    ui.title("💻 Reviewer Workspace")
    ui.caption("Submit software implementations for instant automated structural profiling reviews.")
    ui.divider()

    col1, col2 = ui.columns([1, 1], gap="large")

    with col1:
        ui.markdown("### 🛠️ Code Submission Workspace")
        language = ui.selectbox(
            "Target Programming Language",
            ["Python", "JavaScript", "TypeScript", "Java", "C++", "Go", "HTML/CSS", "Other"],
            label_visibility="collapsed"
        )
        
        code_input = ui.text_area(
            "Paste Code Here",
            height=450,
            placeholder="// Paste code snippet here...",
            label_visibility="collapsed"
        )
        
        analyze_button = ui.button("🚀 Run Comprehensive Code Review", type="primary", use_container_width=True)

    with col2:
        ui.markdown("### 📋 AI Senior Inspector Report")
        
        if analyze_button:
            if not code_input.strip():
                ui.toast("⚠️ Error: Code field empty!", icon="❌")
            else:
                with ui.status("🧠 Processing syntax structures...", expanded=True) as status:
                    try:
                        system_prompt = (
                            "You are an elite Senior Software Engineer. Provide structured feedback covering:\n"
                            "### 🐛 Bugs & Structural Vulnerabilities\n"
                            "### ⚡ Runtime & Memory Efficiency\n"
                            "### 🛠️ Refactored & Optimized Implementation\n\n"
                            "CRITICAL INSTRUCTION: Make sure to output your corrected or optimized code block inside standard markdown "
                            "backticks code blocks so it renders perfectly."
                        )
                        
                        response = client.models.generate_content(
                            model='gemini-2.5-flash',
                            contents=f"Language: {language}\n\nCode:\n```\n{code_input}\n```",
                            config=types.GenerateContentConfig(system_instruction=system_prompt, temperature=0.1)
                        )
                        status.update(label="✅ Analysis Complete!", state="complete")
                        
                        # Save execution details to session state tracking cache
                        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        ui.session_state.review_history.append({
                            "timestamp": timestamp,
                            "language": language,
                            "code": code_input,
                            "report": response.text
                        })
                        
                        # Rendering the feedback + native fast-copy block
                        with ui.container(border=True):
                            ui.markdown("### 📋 Detailed Structural Breakdown")
                            ui.markdown(response.text)
                            
                            ui.divider()
                            
                            ui.markdown("### ✂️ Fast-Copy Raw Content")
                            ui.caption("Hover and click the copy icon on the top right below to grab the entire report and code blocks.")
                            ui.code(response.text, language="markdown")
                            
                    except Exception as e:
                        status.update(label="💥 Failed!", state="error")
                        ui.error(f"Error: {e}")
        else:
            ui.info("Ready for analysis execution profile input parameters.")

# --- PAGE 3: HISTORY LOG ---
elif page == "📜 History Log":
    ui.title("📜 Session Submission History")
    ui.caption("Browse through previous source code evaluations generated during this active window session.")
    ui.divider()
    
    if not ui.session_state.review_history:
        ui.info("No records found yet. Submit some code inside the Reviewer Workspace tab to populate data tables.")
    else:
        # Loop backwards through records so the newest submission shows first
        for idx, record in enumerate(reversed(ui.session_state.review_history)):
            with ui.container():
                ui.markdown(f"""
                <div class="history-card">
                    <span style="color: #ff4b4b; font-weight: bold;">[Record #{len(ui.session_state.review_history) - idx}]</span> 
                    &nbsp;&nbsp;🕒 <b>Timestamp:</b> {record['timestamp']} 
                    &nbsp;&nbsp; | &nbsp;&nbsp; 🛠️ <b>Language:</b> {record['language']}
                </div>
                """, unsafe_allow_html=True)
                
                with ui.expander("🔍 View Original Code Submission"):
                    ui.code(record['code'], language=record['language'].lower())
                    
                with ui.expander("📋 View Generated AI Analysis Report"):
                    ui.markdown(record['report'])
                    ui.divider()
                    ui.caption("Copyable output block:")
                    ui.code(record['report'], language="markdown")
                
                ui.markdown("<br>", unsafe_allow_html=True)


# --- FOOTER SECTION (DEVELOPER CREDITS & COPYRIGHT) ---
ui.markdown("<br><br><br>", unsafe_allow_html=True)
ui.markdown(
    """
    <div style="text-align: center; padding: 1.5rem; border-top: 1px solid rgba(255,255,255,0.05); color: #8b949e; font-size: 0.85rem;">
        <p style="margin-bottom: 0.2rem;">⚡ Built with ❤️ by <b>Sandip Chowdhury</b></p>
        <p style="margin: 0; color: #58a6ff; letter-spacing: 0.5px;">© 2026 RefactorAI. All Rights Reserved.</p>
    </div>
    """, 
    unsafe_allow_html=True
)

with ui.sidebar:
    ui.markdown("<br>" * 8, unsafe_allow_html=True)
    ui.markdown(
        """
        <div style="text-align: center; color: #8b949e; font-size: 0.75rem;">
            <hr style="border-color: rgba(255,255,255,0.05); margin-bottom: 10px;">
            <p style="margin: 0;"><b>Developer:</b> Sandip Chowdhury</p>
            <p style="margin: 0; color: #58a6ff;">© 2026 RefactorAI</p>
        </div>
        """,
        unsafe_allow_html=True
    )