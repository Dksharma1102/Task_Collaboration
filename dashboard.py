# dashboard.py
import streamlit as st
import os
import webbrowser
import subprocess
import sys
from pathlib import Path
import time


# Set page config
st.set_page_config(
    page_title="Task Dashboard",
    page_icon="📊",
    layout="wide"
)

# Custom CSS for styling
st.markdown("""
    <style>
    body {
        background: linear-gradient(to bottom, lightblue, lightyellow);
    }
    .option-card {
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);
        transition: 0.3s;
        margin: 10px;
        text-align: center;
        height: 150px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    .option-card:hover {
        box-shadow: 0 8px 16px 0 rgba(0,0,0,0.2);
    }
    .title {
        font-size: 2.5em;
        text-align: center;
        margin-bottom: 30px;
        color: #1f77b4;
    }
    .stButton>button {
        width: 100%;
        height: 100%;
    }
    .console {
        font-family: monospace;
        background-color: #f0f0f0;
        padding: 10px;
        border-radius: 5px;
        margin-top: 20px;
        max-height: 200px;
        overflow-y: auto;
    }
    </style>
    """, unsafe_allow_html=True)

# Dashboard title
st.markdown('<div class="title">Task Dashboard</div>', unsafe_allow_html=True)

# Console output area
console_output = st.empty()

def log_to_console(message):
    """Add timestamped message to console output"""
    timestamp = time.strftime("%H:%M:%S", time.localtime())
    console_message = f"[{timestamp}] {message}"
    with console_output.container():
        st.markdown(f'<div class="console">{console_message}</div>', unsafe_allow_html=True)
    print(console_message)  # Also log to actual console

def run_python_task():
    try:
        log_to_console("Starting Python task...")
        python_path = sys.executable
        script_path = str(Path(__file__).parent / "pythontask.py")
        
        if not os.path.exists(script_path):
            log_to_console(f"Error: File not found - {script_path}")
            st.error("Python task file not found!")
            return
            
        log_to_console(f"Launching: {python_path} -m streamlit run {script_path}")
        
        # Launch in new tab/window
        if sys.platform == "win32":
            subprocess.Popen([python_path, "-m", "streamlit", "run", script_path], 
                            creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:
            subprocess.Popen([python_path, "-m", "streamlit", "run", script_path],
                            start_new_session=True)
        
        log_to_console("Python task launched successfully")
        st.success("Python task launched in new window!")
        
    except Exception as e:
        error_msg = f"Failed to launch Python task: {str(e)}"
        log_to_console(error_msg)
        st.error(error_msg)

def run_devops_task():
    try:
        log_to_console("Starting DevOps task...")
        python_path = sys.executable
        script_path = str(Path(__file__).parent / "devops.py")
        
        if not os.path.exists(script_path):
            log_to_console(f"Error: File not found - {script_path}")
            st.error("DevOps task file not found!")
            return
            
        log_to_console(f"Launching: {python_path} -m streamlit run {script_path}")
        
        # Launch in new tab/window
        if sys.platform == "win32":
            subprocess.Popen([python_path, "-m", "streamlit", "run", script_path],
                           creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:
            subprocess.Popen([python_path, "-m", "streamlit", "run", script_path],
                           start_new_session=True)
        
        log_to_console("DevOps task launched successfully")
        st.success("DevOps task launched in new window!")
        
    except Exception as e:
        error_msg = f"Failed to launch DevOps task: {str(e)}"
        log_to_console(error_msg)
        st.error(error_msg)

def run_js_task():
    try:
        # Get the absolute path to the HTML file
        base_dir = Path(__file__).parent.resolve()
        html_path = base_dir / "index.html"
        
        log_to_console(f"Looking for HTML file at: {html_path}")
        
        if not html_path.exists():
            raise FileNotFoundError(f"index.html not found at {html_path}")
        
        # Convert path to proper file URI format
        file_uri = html_path.as_uri()
        log_to_console(f"Opening in browser: {file_uri}")
        
        # Get the default browser and force HTML opening
        browser = webbrowser.get()
        
        # Platform-specific solutions
        if sys.platform == "win32":
            # Windows specific - force Chrome if available
            try:
                chrome_path = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
                if os.path.exists(chrome_path):
                    browser = webbrowser.Chrome(chrome_path)
            except:
                pass
        
        # Open in browser (new=2 means new tab if possible)
        browser.open(file_uri, new=2)
        
        log_to_console("JavaScript task opened in browser successfully")
        st.success("JavaScript task opened in browser!")
        
    except Exception as e:
        error_msg = f"Failed to open JS task: {str(e)}"
        log_to_console(error_msg)
        st.error(error_msg)
        # Show debugging information
        st.code(f"""
Current working directory: {os.getcwd()}
Script directory: {Path(__file__).parent.resolve()}
Files in directory: {[f.name for f in Path(__file__).parent.iterdir() if f.is_file()]}
Default browser: {webbrowser.get().name}
""", language='python')


def run_aws_task():
    try:
        log_to_console("Starting AWS task...")
        python_path = sys.executable
        script_path = str(Path(__file__).parent / "AWS_task" / "new.py")
        
        if not os.path.exists(script_path):
            log_to_console(f"Error: File not found - {script_path}")
            st.error("AWS task file not found!")
            return
            
        log_to_console(f"Launching: {python_path} -m streamlit run {script_path}")
        
        if sys.platform == "win32":
            subprocess.Popen([python_path, "-m", "streamlit", "run", script_path],
                           creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:
            subprocess.Popen([python_path, "-m", "streamlit", "run", script_path],
                           start_new_session=True)
        
        log_to_console("AWS task launched successfully")
        st.success("AWS EC2 Management launched in new window!")
        
    except Exception as e:
        error_msg = f"Failed to launch AWS task: {str(e)}"
        log_to_console(error_msg)
        st.error(error_msg)

def run_link_task():
    try:
        log_to_console("Starting linkedin_task_showcase ...")
        python_path = sys.executable
        script_path = str(Path(__file__).parent / "link.py")
        
        if not os.path.exists(script_path):
            log_to_console(f"Error: File not found - {script_path}")
            st.error("linkedin_task_showcase file not found!")
            return
            
        log_to_console(f"Launching: {python_path} -m streamlit run {script_path}")
        
        # Launch in new tab/window
        if sys.platform == "win32":
            subprocess.Popen([python_path, "-m", "streamlit", "run", script_path],
                           creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:
            subprocess.Popen([python_path, "-m", "streamlit", "run", script_path],
                           start_new_session=True)
        
        log_to_console("linkedin_task_showcase  launched successfully")
        st.success("linkedin_task_showcase launched in new window!")
        
    except Exception as e:
        error_msg = f"Failed to launch linkedin_task_showcase: {str(e)}"
        log_to_console(error_msg)
        st.error(error_msg)

# Create columns for the options
col1, col2, col3 ,col4 ,col5= st.columns(5, gap="large")

# Option 1: Python Task
with col1:
    st.markdown("""
    <div class="option-card">
        <h2>Python Task</h2>
        <p>Run Python Streamlit app</p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Run Python", key="python_button"):
        run_python_task()

# Option 2: DevOps Task
with col2:
    st.markdown("""
    <div class="option-card">
        <h2>DevOps Task</h2>
        <p>Run DevOps Streamlit app</p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Run DevOps", key="devops_button"):
        run_devops_task()

# Option 3: JS Task
with col3:
    st.markdown("""
    <div class="option-card">
        <h2>JS Task</h2>
        <p>Open HTML/JS app</p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Run JS", key="js_button"):
        run_js_task()
# Option 4: AWS Task
with col4:
    st.markdown("""
    <div class="option-card">
        <h2>AWS Task</h2>
        <p>Manage EC2 Instances</p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Run AWS", key="aws_button"):
        run_aws_task()

# Option 2: Link Task
with col5:
    st.markdown("""
    <div class="option-card">
        <h2>linkedin_task_showcase</h2>
        <p>Run linkedin Streamlit app</p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Run linkedin", key="link_button"):
        run_link_task()

# Initial console message
log_to_console("Dashboard initialized. Ready to launch tasks.")