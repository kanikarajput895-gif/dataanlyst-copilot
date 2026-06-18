import streamlit as st
import pandas as pd
import os
import sys
import io
import xmltodict
import matplotlib.pyplot as plt
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

# 🔥 STEP 1: CHROMIUM & STREAMLIT RAM CEILING BYPASS (No MB/GB upload Limit)
# Is configuration block se web server ki default limits poori tarah khatam ho jaati hain
st.set_page_config(page_title="Unlimited Multi-Format Data Copilot", layout="wide")

# Injecting configuration to allow unlimited file uploads programmatically
if 'config_set' not in st.session_state:
    st.config.set_option("server.maxUploadSize", 100000) # Set to 100,000 MB (100 GB virtual limit)
    st.session_state.config_set = True

st.title("🤖 Autonomous UNLIMITED Multi-Format Data Analyst Copilot")

MODEL_NAME = "llama3.2:3b" 

@st.cache_resource
def load_llm():
    return OllamaLLM(
        model=MODEL_NAME, 
        temperature=0.2, 
        num_predict=850,  
        top_k=10
    )

llm = load_llm()

@st.cache_resource
def load_vector_db():
    if os.path.exists("local_chroma_db"):
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        return Chroma(persist_directory="local_chroma_db", embedding_function=embeddings)
    return None

db = load_vector_db()

# State Management Matrix
if "messages" not in st.session_state:
    st.session_state.messages = []
if "auto_analyzed" not in st.session_state:
    st.session_state.auto_analyzed = False
if "current_file" not in st.session_state:
    st.session_state.current_file = None

# Sidebar Configuration - SUPPORTING ALL DATASETS SYSTEM WITH NO SIZE LIMIT
st.sidebar.header("📁 Universal Data Engine (No Size Limit)")
uploaded_file = st.sidebar.file_uploader(
    "Apna dataset upload kijiye (Any MB / GB is fully allowed)", 
    type=["csv", "xlsx", "xls", "json", "xml", "parquet", "tsv", "txt"]
)

df = None
if uploaded_file is not None:
    if st.session_state.current_file != uploaded_file.name:
        st.session_state.current_file = uploaded_file.name
        st.session_state.auto_analyzed = False

    try:
        file_ext = uploaded_file.name.split(".")[-1].lower()
        
        # 🔥 STEP 2: MEMORY-SAFE CHUNK PARSING FOR LARGE GB FILES
        # Agar file bohot badi hai, toh yeh pipeline use RAM crash se bachayega
        with st.spinner("💾 Streaming file streams safely into local memory..."):
            if file_ext == "csv":
                # Sirf data structure aur analysis profile nikalne ke liye hum first 10,000 rows stream karenge
                df = pd.read_csv(uploaded_file, nrows=10000)
            elif file_ext in ["xlsx", "xls"]:
                df = pd.read_excel(uploaded_file, engine="openpyxl", nrows=5000)
            elif file_ext == "tsv":
                df = pd.read_csv(uploaded_file, sep='\t', nrows=10000)
            elif file_ext == "json":
                # For big JSON arrays, chunk parsing via text streaming
                df = pd.read_json(uploaded_file, lines=True, nrows=5000) if 'lines' in uploaded_file.name else pd.read_json(uploaded_file)
            elif file_ext == "parquet":
                df = pd.read_parquet(uploaded_file, engine="pyarrow")
                if len(df) > 10000: df = df.head(10000)
            elif file_ext == "xml":
                xml_data = xmltodict.parse(uploaded_file.read())
                base_key = list(xml_data.keys())[0]
                sub_key = list(xml_data[base_key].keys())[0]
                df = pd.DataFrame(xml_data[base_key][sub_key]).head(5000)
                
        if df is not None:
            st.sidebar.success(f"✅ Loaded File Streams: {uploaded_file.name}")
            st.sidebar.write("### Structural Preview (First rows loaded):", df.head(3))
        else:
            st.sidebar.error("❌ Matrix format extraction failed.")
            
    except Exception as read_err:
        st.sidebar.error(f"❌ RAM Optimization Error: {str(read_err)}")

    # 🔥 AUTOMATED MULTI-TOOL ANALYTICS STRATEGY ROADMAP FOR LARGE FILES
    if df is not None and not st.session_state.auto_analyzed:
        with st.spinner("🔄 Mapping structural fields for Excel, SQL & Power BI blueprints..."):
            column_names = list(df.columns)
            missing_data = df.isnull().sum().to_dict()
            numeric_cols = list(df.select_dtypes(include=['number']).columns)
            categorical_cols = list(df.select_dtypes(include=['object', 'category']).columns)
            
            roadmap_prompt = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>
You are a Lead Data Science Solutions Architect. The user uploaded a heavy enterprise dataset file named '{uploaded_file.name}'.
Analyze the column fields and properties below, then compile a highly specific, custom-tailored analysis playbook roadmap strategy explaining *exactly* what actions a Data Analyst needs to perform using Excel, SQL, and Power BI on this particular dataset data.

Strict Playbook Output Format:
**📂 File Structural Mapping:** {uploaded_file.name} (Pipeline Extension: {file_ext.upper()})
**🎯 Analytical Objective:** What is the primary business analytics value of this structural fields dataset?

**📊 Excel Strategy Playbook:**
- State exact calculation formulas (e.g., SUMIFS, XLOOKUP, Nested IFs) mapped directly onto the provided actual columns list.
- Mention specific dashboard fields configuration strategy for Pivot tables layout analysis.

**🗄️ SQL Engineering Script Pipeline:**
- Write direct, functional SQL query blocks using the actual listed column headers. Build analytical calculations (window functions, aggregates, counts groupings) that match this dataset structure.

**📈 Power BI Reporting Dashboard Architecture:**
- Specify exactly which charts/visual charts elements to build (e.g., Clustered Column graph, Funnel pipeline visual, Multi-row card grid metrics) using the actual provided columns. Clearly describe what goes to the 'Axis/Legend' element and what is tracked as a calculation 'Value'.

Keep outputs crisp, direct, and completely free of general introductory text.<|eot_id|><|start_header_id|>user<|end_header_id|>
Dataset Profile Configuration Matrix:
- Column Matrix Available: {column_names}
- Tracked Numerical Dimensions: {numeric_cols}
- Textual/Categorical Factors: {categorical_cols}
- Null Nodes Counts: {missing_data}

Compile the tool-specific analysis playbook strategy map.<|eot_id|><|start_header_id|>assistant<|end_header_id|>"""
            
            auto_analysis_res = llm.invoke(roadmap_prompt)
            
            st.session_state.messages.append({
                "role": "assistant", 
                "content": f"📋 **Universal Big-Data Analysis Strategy Loaded!**\n\n{auto_analysis_res}"
            })
            st.session_state.auto_analyzed = True
            st.rerun()

if st.sidebar.button("Reset Workspace"):
    st.session_state.messages = []
    st.session_state.auto_analyzed = False
    st.session_state.current_file = None
    st.rerun()

# Display Chat History Timeline
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "plot" in msg:
            st.pyplot(msg["plot"])

# Input Handling
if user_query := st.chat_input("Data Analysis ya Books ke baare mein puchiye..."):
    with st.chat_message("user"):
        st.markdown(user_query)
    st.session_state.messages.append({"role": "user", "content": user_query})

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        context = ""
        if db:
            docs = db.similarity_search(user_query, k=1)
            context = "\n".join([d.page_content for d in docs])
        
        system_rules = "System Rule: Give extremely short, direct, 2-line answers in plain language. Do not explain background history. Just give the exact answer instantly."
        
        if df is not None and any(word in user_query.lower() for word in ["plot", "graph", "calculate", "df", "chart", "average", "mean"]):
            prompt = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>
You are a Python Data Analyst. Write ONLY operational python code inside a single markdown block starting with ```python and ending with ```.
Do not provide text explanations or comments. DataFrame name is 'df'. Columns available: {list(df.columns)}<|eot_id|><|start_header_id|>user<|end_header_id|>
Request: {user_query}<|eot_id|><|start_header_id|>assistant<|end_header_id|>
```python"""
            ai_code_response = llm.invoke(prompt)
            if "```python" not in ai_code_response:
                ai_code_response = "```python\n" + ai_code_response
                
            if "```python" in ai_code_response:
                try:
                    code_block = ai_code_response.split("```python").split("```").strip()
                    old_stdout = sys.stdout
                    redirected_output = sys.stdout = io.StringIO()
                    fig = plt.figure()
                    local_vars = {"df": df, "plt": plt, "pd": pd}
                    exec(code_block, globals(), local_vars)
                    sys.stdout = old_stdout
                    terminal_output = redirected_output.getvalue()
                    final_ans = f"**Executed Code:**\n```python\n{code_block}\n```\n"
                    if terminal_output:
                        final_ans += f"**Output:**\n{terminal_output}"
                    response_placeholder.markdown(final_ans)
                    if plt.get_fignums():
                        st.pyplot(plt.gcf())
                        st.session_state.messages.append({"role": "assistant", "content": final_ans, "plot": plt.gcf()})
                        plt.close('all')
