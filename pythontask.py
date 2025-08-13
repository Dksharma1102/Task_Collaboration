import streamlit as st

# This MUST be the first Streamlit command
st.set_page_config(page_title="Python Automation Dashboard !", layout="wide", page_icon="🤖")

# Then import all other modules
import json
import pywhatkit as pt
import smtplib
from email.message import EmailMessage
from twilio.rest import Client
import psutil
from PIL import Image, ImageDraw
import os
import requests
from bs4 import BeautifulSoup
import tweepy
from serpapi import GoogleSearch
import cv2
from cvzone.FaceDetectionModule import FaceDetector
import numpy as np
from email.mime.text import MIMEText
from streamlit_webrtc import webrtc_streamer, AudioProcessorBase
from pydub import AudioSegment
import io
import subprocess
import time
import paramiko
from openai import OpenAI
import random
import math

# Initialize session states
if 'last_task' not in st.session_state:
    st.session_state.last_task = None

if 'ssh_credentials' not in st.session_state:
    st.session_state.ssh_credentials = {
        'ip': '',
        'user': '',
        'password': ''
    }

# SSH Credentials Section
st.sidebar.subheader("SSH Credentials")
with st.sidebar:
    col1, col2 = st.columns(2)
    with col1:
        st.session_state.ssh_credentials['ip'] = st.text_input(
            "Linux IP",
            placeholder="10.115.100.62"
        )
    with col2:
        st.session_state.ssh_credentials['user'] = st.text_input(
            "Username",
            placeholder="root"
        )
    st.session_state.ssh_credentials['password'] = st.text_input(
        "Password",
        type="password"
    )

def execute_ssh_command(command):
    """Execute SSH command using UI-provided credentials"""
    try:
        if not all(st.session_state.ssh_credentials.values()):
            return "Please enter all SSH credentials first"
            
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(
            hostname=st.session_state.ssh_credentials['ip'],
            username=st.session_state.ssh_credentials['user'],
            password=st.session_state.ssh_credentials['password'],
            timeout=10
        )
        stdin, stdout, stderr = client.exec_command(command)
        output = stdout.read().decode()
        error = stderr.read().decode()
        client.close()
        return output or error or "Command executed with no output"
    except Exception as e:
        return f"SSH Error: {str(e)}"

def run_remote_command(command):
    """Run command on remote server using UI credentials"""
    try:
        if not st.session_state.ssh_credentials['ip'] or not st.session_state.ssh_credentials['user']:
            return "", "Please enter SSH IP and Username first", -1
            
        ssh_command = [
            "ssh", 
            f"{st.session_state.ssh_credentials['user']}@{st.session_state.ssh_credentials['ip']}", 
            command
        ]
        result = subprocess.run(ssh_command, capture_output=True, text=True)
        return result.stdout.strip(), result.stderr.strip(), result.returncode
    except Exception as e:
        return "", str(e), -1

def linux_command_assistant(prompt):
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key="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",
    )

    try:
        completion = client.chat.completions.create(
            extra_headers={
                "HTTP-Referer": "<YOUR_SITE_URL>",
                "X-Title": "<YOUR_SITE_NAME>",
            },
            model="deepseek/deepseek-r1-0528-qwen3-8b:free",
            messages=[
                {
                    "role": "system",
                    "content": "You are a RedHat RHEL 9.6 Linux kernel expert. Provide only a single Linux command with no explanations or additional text."
                },
                {
                    "role": "user",
                    "content": f"Give me the Linux command for: {prompt}"
                }
            ]
        )
        
        command = completion.choices[0].message.content
        command = command.replace("`", "").strip().split("\n")[0]
        
        output, error, code = run_remote_command(command)
        return (output, error, code), command
        
    except Exception as e:
        raise Exception(f"Failed to get command from OpenRouter: {e}")

CONFIG = {
    "twilio": {
        "account_sid": "AC06fc3dabb38d357fe8394580d02c97a9",
        "auth_token": "8eff4772e706b20b0b6fed5ee94c7e46",
        "sms_number": "+17853678119"
    },
    "email": {
        "sender": "dahgaming97@gmail.com",
        "app_password": "qynu ayoi eihs fjdi"
    },
    "twitter": {
        "api_key": "kiupSyRyXfysRel1x4EEt8Jew",
        "api_secret": "k2G3NJa4hoCrI88yBi1OHskpW2yLj0OXfAgsm3GhDJzXbmNSQJ",
        "access_token": "1942508004445749248-yUWugrFEARj2V5V4TmGYid0lx431ZU",
        "access_secret": "miLi6rMAQ7yMomEcZzqGRXYH8XcVo56wltwHBpxT0fqpj"
    },
    "serpapi": {
        "api_key": "ca2e17c1244e8e5eebfc1a86c970112e0e98da286b5143e67f6cbf338cbf5952"
    },
    "gemini": {
        "api_key": "AIzaSyCfovZzYngtu2GdBt2ibmK1d3QGJ4Bex7E"
    }
}

class Recorder(AudioProcessorBase):
    def _init_(self):
        self.recorded_audio = b""

    def recv_queued(self, frames):
        self.recorded_audio += b"".join(frames)
        return frames[0] if frames else None

def record_audio():
    ctx = webrtc_streamer(key="audio", mode="RECVONLY", audio_processor_factory=Recorder)
    if ctx.state.playing:
        timeout = 10
        start = time.time()
        while time.time() - start < timeout:
            if hasattr(ctx, "audio_processor") and ctx.audio_processor and hasattr(ctx.audio_processor, "recorded_audio"):
                if ctx.audio_processor.recorded_audio:
                    return ctx.audio_processor.recorded_audio
            time.sleep(0.5)
    return None

def transcribe_audio(raw_bytes):
    try:
        with open("temp_audio.wav", "wb") as f:
            f.write(raw_bytes)
        
        result = subprocess.run(
            ["whisper", "temp_audio.wav", "--model", "tiny", "--language", "en", "--output_format", "txt"],
            capture_output=True,
            text=True
        )
        
        with open("temp_audio.txt", "r") as f:
            transcription = f.read()
        
        os.remove("temp_audio.wav")
        os.remove("temp_audio.txt")
        
        return transcription.strip()
    except Exception as e:
        return f"Error in transcription: {str(e)}"

def read_ram():
    ram = psutil.virtual_memory()
    return {
        "Total RAM": f"{ram.total / (1024**3):.2f} GB",
        "Used RAM": f"{ram.used / (1024**3):.2f} GB",
        "RAM Usage": f"{ram.percent:.1f}%",
        "Processes": sorted([
            {
                "PID": p.info['pid'], "Name": p.info['name'],
                "User": p.info['username'] or 'N/A',
                "Memory (MB)": round(p.info['memory_info'].rss / (1024**2), 2),
                "CPU (%)": p.info['cpu_percent']
            } for p in psutil.process_iter(['pid', 'name', 'username', 'memory_info', 'cpu_percent'])
            if p.info['memory_info']
        ], key=lambda x: x['Memory (MB)'], reverse=True)[:30]
    }

def send_whatsapp(number, message):
    try:
        pt.sendwhatmsg_instantly(number, message, 10, True, 3)
        return "WhatsApp message sent successfully"
    except Exception as e:
        return f"Failed to send WhatsApp: {str(e)}"

def send_email(receiver, subject, body):
    try:
        msg = EmailMessage()
        msg["From"] = CONFIG['email']['sender']
        msg["To"] = receiver
        msg["Subject"] = subject
        msg.set_content(body)
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(CONFIG['email']['sender'], CONFIG['email']['app_password'])
            server.send_message(msg)
        return "Email sent successfully"
    except Exception as e:
        return f"Failed to send email: {str(e)}"

def send_whatsapp_anon(number, message):
    try:
        Client(CONFIG['twilio']['account_sid'], CONFIG['twilio']['auth_token']).messages.create(
            body=message, from_=CONFIG['twilio']['whatsapp_number'], to=f"whatsapp:+91{number}"
        )
        return "Anonymous WhatsApp sent successfully"
    except Exception as e:
        return f"Failed to send anonymous WhatsApp: {str(e)}"

def send_sms(number, message):
    try:
        Client(CONFIG['twilio']['account_sid'], CONFIG['twilio']['auth_token']).messages.create(
            body=message, from_=CONFIG['twilio']['sms_number'], to=number
        )
        return "SMS sent successfully"
    except Exception as e:
        return str(e)

def make_call(number):
    try:
        Client(CONFIG['twilio']['account_sid'], CONFIG['twilio']['auth_token']).calls.create(
            to=f"+91{number}", from_=CONFIG['twilio']['sms_number'], url="http://demo.twilio.com/docs/voice.xml"
        )
        return "Call initiated successfully"
    except Exception as e:
        return f"Failed to make call: {str(e)}"

def google_search(query):
    try:
        return GoogleSearch({"q": query, "api_key": CONFIG['serpapi']['api_key']}).get_dict().get("organic_results", [])
    except Exception as e:
        st.error(f"Search failed: {str(e)}")
        return []

def post_tweet(message):
    try:
        auth = tweepy.OAuth1UserHandler(
            CONFIG['twitter']['api_key'], 
            CONFIG['twitter']['api_secret'], 
            CONFIG['twitter']['access_token'], 
            CONFIG['twitter']['access_secret']
        )
        tweepy.API(auth).update_status(message)
        return "Tweet posted successfully"
    except Exception as e:
        return f"Failed to post tweet: {str(e)}"

def scrape_website(url):
    try:
        response = requests.get(url)
        soup = BeautifulSoup(response.text, 'html.parser')
        return soup.get_text("\n", strip=True)[:1000], [a['href'] for a in soup.find_all('a', href=True)][:5]
    except Exception as e:
        return f"Failed to scrape website: {str(e)}", []

def send_anonymous_email(receiver, subject, body):
    try:
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = "anonymous@unknown.com"
        msg['To'] = receiver
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(CONFIG['email']['sender'], CONFIG['email']['app_password'])
            server.sendmail(msg['From'], receiver, msg.as_string())
        return "Anonymous email sent successfully"
    except Exception as e:
        return f"Failed to send anonymous email: {str(e)}"

def tuple_vs_list():
    return [
        {"Type": "Tuple", "Details": "Immutable, fixed data, memory efficient"},
        {"Type": "List", "Details": "Mutable, dynamic data, more functions"}
    ]

def create_digital_image():
    try:
        # Create blank image
        width, height = 800, 600
        img = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(img)
        
        # Generate random colors
        def random_color():
            return (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
        
        # Random background color (10% chance)
        if random.random() < 0.1:
            bg_color = random_color()
            img = Image.new('RGB', (width, height), color=bg_color)
            draw = ImageDraw.Draw(img)
        
        # Random number of shapes (3-8)
        num_shapes = random.randint(3, 8)
        
        for _ in range(num_shapes):
            shape_type = random.choice(['rectangle', 'ellipse', 'polygon'])
            color = random_color()
            outline_color = random_color()
            
            if shape_type == 'rectangle':
                x1 = random.randint(0, width-200)
                y1 = random.randint(0, height-200)
                x2 = x1 + random.randint(100, 400)
                y2 = y1 + random.randint(100, 400)
                draw.rectangle([x1, y1, x2, y2], 
                              fill=color, 
                              outline=outline_color,
                              width=random.randint(1, 5))
            
            elif shape_type == 'ellipse':
                x1 = random.randint(0, width-200)
                y1 = random.randint(0, height-200)
                x2 = x1 + random.randint(100, 400)
                y2 = y1 + random.randint(100, 400)
                draw.ellipse([x1, y1, x2, y2], 
                            fill=color, 
                            outline=outline_color,
                            width=random.randint(1, 5))
            
            elif shape_type == 'polygon':
                sides = random.randint(3, 6)
                center_x = random.randint(100, width-100)
                center_y = random.randint(100, height-100)
                radius = random.randint(50, 200)
                points = []
                for i in range(sides):
                    angle = 2 * 3.14159 * i / sides
                    x = center_x + radius * math.cos(angle)
                    y = center_y + radius * math.sin(angle)
                    points.append((x, y))
                draw.polygon(points, 
                            fill=color, 
                            outline=outline_color,
                            width=random.randint(1, 5))
        
        # Random lines (30% chance)
        if random.random() < 0.3:
            num_lines = random.randint(1, 5)
            for _ in range(num_lines):
                draw.line([(random.randint(0, width), random.randint(0, height)),
                          (random.randint(0, width), random.randint(0, height))],
                         fill=random_color(),
                         width=random.randint(1, 5))
        
        img_path = "digital_image.png"
        img.save(img_path)
        return img_path
    except Exception as e:
        st.error(f"Error creating image: {e}")
        return None

def swap_faces(path1, path2):
    try:
        detector = FaceDetector()
        img1 = cv2.imread(path1)
        img2 = cv2.imread(path2)
        
        if img1 is None or img2 is None:
            return "Error: Could not read one or both images"
        
        img1, faces1 = detector.findFaces(img1)
        img2, faces2 = detector.findFaces(img2)
        
        if not faces1 or not faces2:
            return "Face not detected in one or both images"
        
        x1, y1, w1, h1 = faces1[0]['bbox']
        x2, y2, w2, h2 = faces2[0]['bbox']
        
        face2 = cv2.resize(img2[y2:y2+h2, x2:x2+w2], (w1, h1))
        img1[y1:y1+h1, x1:x1+w1] = face2
        
        result_path = "swapped_faces.jpg"
        cv2.imwrite(result_path, img1)
        return result_path
    except Exception as e:
        return f"Error in face swap: {str(e)}"

# Custom CSS for better styling
st.markdown("""
<style>
    .stApp {
        background-color: #f5f5f5;
    }
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        border-radius: 5px;
        padding: 0.5rem 1rem;
        border: none;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #45a049;
    }
    .stSelectbox, .stTextInput, .stTextArea {
        background-color: white;
        border-radius: 5px;
    }
    .stAlert {
        border-radius: 5px;
    }
    .task-card {
        background-color: white;
        border-radius: 10px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }
    .task-title {
        color: #2c3e50;
        margin-bottom: 1rem;
        border-bottom: 2px solid #4CAF50;
        padding-bottom: 0.5rem;
    }
    .stMarkdown h2 {
        color: #2c3e50;
    }
    .stFileUploader>div>div>div>div {
        color: #2c3e50;
    }
    .stProgress>div>div>div>div {
        background-color: #4CAF50;
    }
</style>
""", unsafe_allow_html=True)

st.title("🚀 Python Automation Dashboard")

# Linux Command Section
st.header("🐧 Linux Command Automation")

mode = st.radio("Command Mode", ["Direct Command", "AI Assistant"], horizontal=True)

if mode == "Direct Command":
    st.subheader("Run Linux Command via SSH")
    command_option = st.selectbox("Choose a Linux Command to Run", [
        "date", "cal", "whoami", "hostname", "uptime",
        "free -h", "df -h", "ls", "ls -l", "pwd",
        "cd /", "cd ~", "cd /tmp", "mkdir test_dir", "rmdir test_dir",
        "touch file.txt", "rm file.txt", "cat /etc/os-release", "uname -a", "top -n 1 -b",
        "ps aux", "killall firefox", "ping -c 3 google.com", "ifconfig", "ip a",
        "netstat -tulnp", "ss -tuln", "du -sh *", "tree", "find / -name file.txt",
        "grep 'root' /etc/passwd", "echo Hello World", "history", "who", "w",
        "adduser testuser", "deluser testuser", "chmod +x script.sh", "chown user:user file",
        "lsblk", "mount", "umount", "df", "crontab -l", "journalctl -xe", 
        "systemctl status sshd", "service apache2 restart", "reboot", "shutdown now"
    ])
    
    if st.button("Run Selected Command"):
        output = execute_ssh_command(command_option)
        st.code(output)

else:
    st.subheader("🤖 AI Command Assistant")
    prompt = st.text_input("Describe what you want to do:")
    if st.button("Generate and Execute Command"):
        if not all(st.session_state.ssh_credentials.values()):
            st.error("Please enter all SSH credentials first")
        else:
            with st.spinner("Generating and executing command..."):
                try:
                    (output, error, code), command = linux_command_assistant(prompt)
                    st.markdown(f"*Generated Command:* {command}")
                    
                    if code == 0:
                        st.success("Command executed successfully!")
                        if output:
                            st.code(output)
                    else:
                        st.error("Command failed to execute")
                        if error:
                            st.code(error)
                except Exception as e:
                    st.error(f"Error: {str(e)}")

# Smart Task Menu - Fixed version
st.sidebar.header("📋 Smart Task Menu")
task_options = {
    "1": "Read RAM Usage",
    "2": "Send WhatsApp Message",
    "3": "Send Email",
    "4": "Send WhatsApp Anonymously",
    "5": "Send SMS",
    "6": "Make a Call",
    "7": "Google Search",
    "8": "Post to Twitter",
    "9": "Scrape Website",
    "10": "Send Anonymous Email",
    "11": "Tuple vs List Comparison",
    "12": "Create Digital Image",
    "13": "Swap Faces"
}

# Display the selectbox with formatted options
selected_task = st.sidebar.selectbox(
    "Select Task",
    options=[f"{k}. {v}" for k, v in task_options.items()],
    key="task_selector"
)

# Extract the task number from the selection
task_number = selected_task.split(".")[0].strip()

# Clear previous outputs when switching tasks
if 'last_task' not in st.session_state or st.session_state.last_task != task_number:
    st.session_state.last_task = task_number
    st.empty()  # Clear previous content

try:
    # Task 1: Read RAM Usage
    if task_number == "1":
        st.markdown('<div class="task-card"><h2 class="task-title">💾 RAM Usage Monitor</h2>', unsafe_allow_html=True)
        with st.spinner("Fetching RAM information..."):
            r = read_ram()
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total RAM", r['Total RAM'])
            with col2:
                st.metric("Used RAM", r['Used RAM'])
            with col3:
                st.metric("RAM Usage", r['RAM Usage'])
            st.subheader("Top Processes")
            st.dataframe(r['Processes'])
        st.markdown('</div>', unsafe_allow_html=True)

    # Task 2: Send WhatsApp Message
    elif task_number == "2":
        st.markdown('<div class="task-card"><h2 class="task-title">💬 Send WhatsApp Message</h2>', unsafe_allow_html=True)
        number = st.text_input("Phone Number (with country code)", placeholder="+919876543210")
        message = st.text_area("Message", height=150)
        
        if st.button("Use Voice Input"):
            audio_bytes = record_audio()
            if audio_bytes:
                message = transcribe_audio(audio_bytes)
                st.text_area("Transcribed Message", value=message)
        
        if st.button("Send WhatsApp"):
            if number and message:
                result = send_whatsapp(number, message)
                st.success(result)
            else:
                st.warning("Please enter both phone number and message")
        st.markdown('</div>', unsafe_allow_html=True)

    # Task 3: Send Email
    elif task_number == "3":
        st.markdown('<div class="task-card"><h2 class="task-title">✉ Send Email</h2>', unsafe_allow_html=True)
        receiver = st.text_input("Receiver Email", placeholder="recipient@example.com")
        subject = st.text_input("Subject", placeholder="Important message")
        body = st.text_area("Body", height=200, placeholder="Type your email content here...")
        
        if st.button("Send Email"):
            if receiver and subject and body:
                result = send_email(receiver, subject, body)
                st.success(result)
            else:
                st.warning("Please fill all fields")
        st.markdown('</div>', unsafe_allow_html=True)

    # Task 4: Send WhatsApp Anonymously
    elif task_number == "4":
        st.markdown('<div class="task-card"><h2 class="task-title">👤 Send WhatsApp Anonymously</h2>', unsafe_allow_html=True)
        number = st.text_input("Phone Number (with country code)", placeholder="+919876543210")
        message = st.text_area("Message", height=150)
        
        if st.button("Send Anonymously"):
            if number and message:
                result = send_whatsapp_anon(number, message)
                st.success(result)
            else:
                st.warning("Please enter both phone number and message")
        st.markdown('</div>', unsafe_allow_html=True)

    # Task 5: Send SMS
    elif task_number == "5":
        st.markdown('<div class="task-card"><h2 class="task-title">📱 Send SMS</h2>', unsafe_allow_html=True)
        number = st.text_input("Phone Number (with country code)", placeholder="+919876543210")
        message = st.text_area("Message", height=150)
        
        if st.button("Send SMS"):
            if number and message:
                result = send_sms(number, message)
                st.success(result)
            else:
                st.warning("Please enter both phone number and message")
        st.markdown('</div>', unsafe_allow_html=True)

    # Task 6: Make a Call
    elif task_number == "6":
        st.markdown('<div class="task-card"><h2 class="task-title">📞 Make a Call</h2>', unsafe_allow_html=True)
        number = st.text_input("Phone Number (with country code)", placeholder="+919876543210")
        
        if st.button("Call"):
            if number:
                result = make_call(number)
                st.success(result)
            else:
                st.warning("Please enter a phone number")
        st.markdown('</div>', unsafe_allow_html=True)

    # Task 7: Google Search
    elif task_number == "7":
        st.markdown('<div class="task-card"><h2 class="task-title">🔍 Google Search</h2>', unsafe_allow_html=True)
        query = st.text_input("Search Query", placeholder="Python automation")
        
        if st.button("Use Voice Input"):
            audio_bytes = record_audio()
            if audio_bytes:
                query = transcribe_audio(audio_bytes)
                st.text_input("Transcribed Query", value=query)
        
        if st.button("Search"):
            if query:
                with st.spinner("Searching..."):
                    results = google_search(query)
                    if results:
                        for r in results[:5]:
                            st.markdown(f"- [{r['title']}]({r['link']}): {r.get('snippet', '')}")
                    else:
                        st.warning("No results found")
            else:
                st.warning("Please enter a search query")
        st.markdown('</div>', unsafe_allow_html=True)

    # Task 8: Post to Twitter
    elif task_number == "8":
        st.markdown('<div class="task-card"><h2 class="task-title">🐦 Post to Twitter</h2>', unsafe_allow_html=True)
        tweet = st.text_area("Tweet Content", height=150, placeholder="What's happening?")
        
        if st.button("Post Tweet"):
            if tweet:
                result = post_tweet(tweet)
                st.success(result)
            else:
                st.warning("Please enter tweet content")
        st.markdown('</div>', unsafe_allow_html=True)

    # Task 9: Scrape Website
    elif task_number == "9":
        st.markdown('<div class="task-card"><h2 class="task-title">🌐 Scrape Website</h2>', unsafe_allow_html=True)
        url = st.text_input("Website URL", placeholder="https://example.com")
        
        if st.button("Scrape"):
            if url:
                with st.spinner("Scraping website..."):
                    text, links = scrape_website(url)
                    st.subheader("Extracted Text")
                    st.text(text)
                    st.subheader("Links Found")
                    st.write(links)
            else:
                st.warning("Please enter a website URL")
        st.markdown('</div>', unsafe_allow_html=True)

    # Task 10: Send Anonymous Email
    elif task_number == "10":
        st.markdown('<div class="task-card"><h2 class="task-title">🕵 Send Anonymous Email</h2>', unsafe_allow_html=True)
        
        with st.form("anon_email_form"):
            receiver = st.text_input("Receiver Email", placeholder="recipient@example.com")
            subject = st.text_input("Subject", placeholder="Your subject here")
            body = st.text_area("Body", height=200, placeholder="Type your message here...")
            
            submitted = st.form_submit_button("Send Email Anonymously")
            if submitted:
                if receiver and subject and body:
                    with st.spinner("Sending anonymous email..."):
                        result = send_anonymous_email(receiver, subject, body)
                        st.success(result)
                else:
                    st.warning("Please fill all fields")
        st.markdown('</div>', unsafe_allow_html=True)

    # Task 11: Tuple vs List
    elif task_number == "11":
        st.markdown('<div class="task-card"><h2 class="task-title">📊 Tuple vs List Comparison</h2>', unsafe_allow_html=True)
        
        st.write("Here's a comparison between Python tuples and lists:")
        
        comparison_data = tuple_vs_list()
        st.table(comparison_data)
        
        # Add visual comparison
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("*Tuple Example*")
            st.code("""
            # Immutable sequence
            point = (10, 20)
            # point[0] = 5  # This would raise an error
            """)
            
        with col2:
            st.markdown("*List Example*")
            st.code("""
            # Mutable sequence
            colors = ['red', 'green', 'blue']
            colors[0] = 'yellow'  # This works
            colors.append('purple') # This works
            """)
        
        st.markdown('</div>', unsafe_allow_html=True)

    # Task 12: Create Digital Image
    elif task_number == "12":
        st.markdown('<div class="task-card"><h2 class="task-title">🎨 Create Digital Image</h2>', unsafe_allow_html=True)
        
        st.write("Click the button below to generate a sample digital image:")
        
        if st.button("Generate Digital Art", key="generate_image"):
            with st.spinner("Creating your digital masterpiece..."):
                image_path = create_digital_image()
                if image_path:
                    st.success("Image created successfully!")
                    col1, col2 = st.columns([1, 3])
                    with col1:
                        st.image(image_path, caption="Generated Digital Art", width=300)
                    with col2:
                        st.write("### Image Details")
                        st.write("""
                        - Type: PNG
                        - Dimensions: 800x600 pixels
                        - Background: White
                        - Shapes: Blue ellipse with black border
                        """)
                    os.remove(image_path)
                else:
                    st.error("Failed to create image")
        
        st.markdown('</div>', unsafe_allow_html=True)

    # Task 13: Swap Faces
    elif task_number == "13":
        st.markdown('<div class="task-card"><h2 class="task-title">😄 Swap Faces</h2>', unsafe_allow_html=True)
        
        st.write("Upload two images with faces to swap them:")
        
        col1, col2 = st.columns(2)
        images = []
        
        with col1:
            st.subheader("First Image")
            i1 = st.file_uploader("Upload image 1", type=["jpg", "jpeg", "png"], key="img1")
            if i1:
                st.image(i1, caption="First Image", use_column_width=True)
                images.append(i1)
        
        with col2:
            st.subheader("Second Image")
            i2 = st.file_uploader("Upload image 2", type=["jpg", "jpeg", "png"], key="img2")
            if i2:
                st.image(i2, caption="Second Image", use_column_width=True)
                images.append(i2)
        
        if len(images) == 2 and st.button("Swap Faces Now", key="swap_faces"):
            with st.spinner("Working on the face swap magic..."):
                img1_path = "temp1.jpg"
                img2_path = "temp2.jpg"
                
                with open(img1_path, "wb") as f:
                    f.write(i1.getbuffer())
                with open(img2_path, "wb") as f:
                    f.write(i2.getbuffer())
                
                result = swap_faces(img1_path, img2_path)
                
                if result and result.endswith(".jpg"):
                    st.success("Face swap successful!")
                    st.image(result, caption="Swapped Faces Result", use_column_width=True)
                    
                    # Clean up temporary files
                    for f in [img1_path, img2_path, result]:
                        if os.path.exists(f):
                            os.remove(f)
                else:
                    st.error(result or "Face swap failed. Make sure both images contain detectable faces.")
        
        st.markdown('</div>', unsafe_allow_html=True)

except Exception as e:
    st.error(f"An error occurred: {str(e)}")