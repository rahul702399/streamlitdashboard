# Complete Streamlit Dashboard Code (Without Sensitive Information)

```python
import streamlit as st
import sys
import smtplib
from email.mime.text import MIMEText
from twilio.rest import Client
import requests
import json
from googlesearch import search
from openai import OpenAI
import tweepy
import webbrowser
import os
import subprocess
import paramiko
import time
import socket
import boto3
from botocore.exceptions import NoCredentialsError
from io import StringIO

# Set page config with expanded sidebar by default
st.set_page_config(
    page_title="Multi-Tool Dashboard",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for unified theme
st.markdown("""
<style>
:root {
    --primary: #4CAF50;
    --secondary: #2196F3;
    --danger: #f44336;
    --warning: #ff9800;
    --dark: #0e1117;
    --light-dark: #161b22;
    --text: #f0f0f0;
}

.stApp {
    background-color: var(--dark);
    color: var(--text);
}

.stSidebar {
    background-color: var(--light-dark) !important;
}

h1, h2, h3, h4, h5, h6 {
    color: var(--primary) !important;
}

.stButton>button {
    border: 1px solid var(--primary) !important;
    color: var(--text) !important;
    background-color: var(--light-dark) !important;
}

.stButton>button:hover {
    background-color: var(--primary) !important;
    color: white !important;
}

.stTextInput>div>div>input, .stTextArea>div>div>textarea {
    color: white !important;
    background-color: var(--light-dark) !important;
}

.stSelectbox>div>div>select {
    color: white !important;
    background-color: var(--light-dark) !important;
}

.stNumberInput>div>div>input {
    color: white !important;
    background-color: var(--light-dark) !important;
}

.logo {
    text-align: center;
    margin-top: -20px;
    margin-bottom: 20px;
}

.section-header {
    color: var(--secondary) !important;
    font-weight: bold;
    margin-top: 20px;
    border-bottom: 1px solid var(--secondary);
    padding-bottom: 5px;
}

.project-card {
    border-radius: 8px;
    padding: 15px;
    margin-bottom: 20px;
    background-color: var(--light-dark);
    border-left: 4px solid var(--primary);
}

.log-output {
    background-color: #1e1e1e;
    border-radius: 4px;
    padding: 10px;
    font-family: monospace;
    white-space: pre;
    overflow-x: auto;
    max-height: 300px;
}

.connection-status {
    padding: 8px 12px;
    border-radius: 4px;
    font-weight: bold;
    margin-bottom: 15px;
}

.connected {
    background-color: rgba(40, 167, 69, 0.2);
    color: #28a745;
    border: 1px solid #28a745;
}

.disconnected {
    background-color: rgba(220, 53, 69, 0.2);
    color: #dc3545;
    border: 1px solid #dc3545;
}

.tab-content {
    padding-top: 15px;
}

.command-box {
    background-color: #1e1e1e;
    border-radius: 5px;
    padding: 10px;
    margin: 10px 0;
    font-family: monospace;
    border-left: 3px solid var(--secondary);
}

.gui-container {
    border: 1px solid #444;
    border-radius: 8px;
    padding: 15px;
    margin-bottom: 20px;
    background-color: var(--light-dark);
}

.menu-choice-box {
    margin-top: 15px;
    padding: 15px;
    background-color: #1e1e1e;
    border-radius: 8px;
    border-left: 3px solid var(--warning);
}

.status-badge {
    padding: 3px 8px;
    border-radius: 12px;
    font-size: 0.8em;
    font-weight: bold;
    margin-left: 10px;
}

.running {
    background-color: rgba(40, 167, 69, 0.2);
    color: #28a745;
}

.stopped {
    background-color: rgba(220, 53, 69, 0.2);
    color: #dc3545;
}

.aws-card {
    border-radius: 8px;
    padding: 15px;
    margin-bottom: 20px;
    background-color: var(--light-dark);
    border-left: 4px solid #FF9900;
}

.s3-card {
    border-radius: 8px;
    padding: 15px;
    margin-bottom: 20px;
    background-color: var(--light-dark);
    border-left: 4px solid #569A31;
}
</style>
""", unsafe_allow_html=True)

# Initialize session states
if 'app_state' not in st.session_state:
    st.session_state.app_state = {
        'ssh': None,
        'connection_status': 'disconnected',
        'active_section': 'home',
        'menu_app': {
            'output': "",
            'container_running': False,
            'build_log': "",
            'container_id': None,
            'waiting_for_choice': False,
            'last_choice': None
        },
        'flask_app': {
            'output': "",
            'container_running': False,
            'build_log': "",
            'container_id': None,
            'flask_url': "http://172.28.32.16:5000"
        },
        'dind': {
            'container_running': False,
            'container_id': None,
            'logs': "",
            'nested_containers': []
        },
        'apache': {
            'container_running': False,
            'container_id': None,
            'build_log': "",
            'port': 8090,
            'logs': "",
            'url': "http://172.28.32.16:8090"
        },
        'firefox': {
            'container_running': False,
            'container_id': None,
            'logs': "",
            'xhost_enabled': False
        },
        'vlc': {
            'container_running': False,
            'container_id': None,
            'logs': "",
            'xhost_enabled': False
        },
        'ec2_instance_id': None,
        'ec2_public_ip': None
    }

# JavaScript Projects Configuration
javascript_projects = {
    "location": {
        "path": r"C:\Users\hp\Documents\javascripttask\location\location.html",
        "description": "Check your current location using geolocation API",
        "icon": "📍"
    },
    "ip with location": {
        "path": r"C:\Users\hp\Documents\javascripttask\iplocation\iplocation.html",
        "description": "Get your IP address with your current location",
        "icon": "🌐"
    },
    "all in one location + direction": {
        "path": r"C:\Users\hp\Documents\javascripttask\all-location\alllocation.html",
        "description": "Get your current location, show on map, route planner & nearby places",
        "icon": "🗺️"
    },
    "click photo & video or download it": {
        "path": r"C:\Users\hp\Documents\javascripttask\camera\photo.html",
        "description": "Click photo or record video and download it",
        "icon": "📷"
    },
    "send whatsapp message": {
        "path": r"C:\Users\hp\Documents\javascripttask\whatsapp\whatsapp.html",
        "description": "Send WhatsApp message using WhatsApp Web API",
        "icon": "💬"
    },
    "email your clicked photo": {
        "path": r"C:\Users\hp\Documents\javascripttask\emailphoto\emailphotojs.html",
        "description": "Click your photo and email it to anyone",
        "icon": "📧"
    },
    "send sms using twilio": {
        "path": r"C:\Users\hp\Documents\javascripttask\twilio-sms-project\send-sms.html",
        "description": "Send SMS to any number using Twilio API",
        "icon": "📱"
    },
    "last email information": {
        "path": r"C:\Users\hp\Documents\gmail-last-email\index.js",
        "description": "Get information about your last received email",
        "icon": "✉️",
        "type": "node"
    }
}

# Helper functions for Docker projects
def test_ssh_connection(host, port, username, password):
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(host, port=port, username=username, password=password, timeout=10)
        ssh.close()
        return True
    except Exception as e:
        st.error(f"Connection error: {str(e)}")
        return False

def execute_ssh_command(command, wait_time=1.0):
    if not st.session_state.app_state['ssh']:
        st.error("SSH connection not established")
        return ""
    
    try:
        stdin, stdout, stderr = st.session_state.app_state['ssh'].exec_command(command, get_pty=True)
        time.sleep(wait_time)
        output = stdout.read().decode()
        error = stderr.read().decode()
        
        if error:
            st.error(f"Command error: {error}")
        
        return output
    except Exception as e:
        st.error(f"Execution failed: {str(e)}")
        return ""

def manage_container(project, action):
    if project == "dind":
        if action == "start":
            execute_ssh_command("docker rm -f dind-test 2>/dev/null")
            container_id = execute_ssh_command(
                "docker run --privileged -d --name dind-test docker:dind"
            ).strip()
            
            if container_id:
                st.session_state.app_state['dind']['container_id'] = container_id
                st.session_state.app_state['dind']['container_running'] = True
                st.success("DinD container started successfully!")
                time.sleep(5)
            else:
                st.error("Failed to start DinD container")
        
        elif action == "stop":
            output = execute_ssh_command("docker stop dind-test && docker rm dind-test")
            st.session_state.app_state['dind']['container_running'] = False
            st.session_state.app_state['dind']['container_id'] = None
            st.session_state.app_state['dind']['logs'] = ""
            st.session_state.app_state['dind']['nested_containers'] = []
            st.success("DinD container stopped!")
        
        return
    
    if project == "apache":
        if action == "start":
            execute_ssh_command("docker rm -f apache-container 2>/dev/null")
            port = st.session_state.app_state['apache']['port']
            container_id = execute_ssh_command(
                f"docker run -d --name apache-container -p {port}:80 my-apache-server"
            ).strip()
            
            if container_id:
                st.session_state.app_state['apache']['container_id'] = container_id
                st.session_state.app_state['apache']['container_running'] = True
                st.session_state.app_state['apache']['url'] = f"http://172.28.32.16:{port}"
                st.success(f"Apache container started on port {port}!")
            else:
                st.error("Failed to start Apache container")
        
        elif action == "stop":
            output = execute_ssh_command("docker stop apache-container && docker rm apache-container")
            st.session_state.app_state['apache']['container_running'] = False
            st.session_state.app_state['apache']['container_id'] = None
            st.session_state.app_state['apache']['logs'] = ""
            st.success("Apache container stopped!")
        
        return
    
    if project == "firefox":
        if action == "start":
            execute_ssh_command("xhost +local:docker")
            st.session_state.app_state['firefox']['xhost_enabled'] = True
            
            container_id = execute_ssh_command(
                "docker run -it --rm -d --name firefox-container " +
                "-e DISPLAY=$DISPLAY " +
                "-v /tmp/.X11-unix:/tmp/.X11-unix " +
                "-v /etc/machine-id:/etc/machine-id:ro " +
                "--net host " +
                "firefoxcon:latest"
            ).strip()
            
            if container_id:
                st.session_state.app_state['firefox']['container_id'] = container_id
                st.session_state.app_state['firefox']['container_running'] = True
                st.success("Firefox container started successfully!")
            else:
                st.error("Failed to start Firefox container")
        
        elif action == "stop":
            output = execute_ssh_command("docker stop firefox-container && docker rm firefox-container")
            st.session_state.app_state['firefox']['container_running'] = False
            st.session_state.app_state['firefox']['container_id'] = None
            st.session_state.app_state['firefox']['logs'] = ""
            st.success("Firefox container stopped!")
        
        return
    
    if project == "vlc":
        if action == "start":
            execute_ssh_command("xhost +local:docker")
            st.session_state.app_state['vlc']['xhost_enabled'] = True
            
            container_id = execute_ssh_command(
                "docker run -it --rm -d --name vlc-container " +
                "-e DISPLAY=$DISPLAY " +
                "-e XDG_RUNTIME_DIR=/tmp " +
                "-v /tmp/.X11-unix:/tmp/.X11-unix " +
                "-v /run/user/$(id -u)/pulse:/run/user/$(id -u)/pulse " +
                "--net host " +
                "--device /dev/snd " +
                "--device /dev/dri " +
                "vlc-con:latest"
            ).strip()
            
            if container_id:
                st.session_state.app_state['vlc']['container_id'] = container_id
                st.session_state.app_state['vlc']['container_running'] = True
                st.success("VLC container started successfully!")
            else:
                st.error("Failed to start VLC container")
        
        elif action == "stop":
            output = execute_ssh_command("docker stop vlc-container && docker rm vlc-container")
            st.session_state.app_state['vlc']['container_running'] = False
            st.session_state.app_state['vlc']['container_id'] = None
            st.session_state.app_state['vlc']['logs'] = ""
            st.success("VLC container stopped!")
        
        return
    
    container_name = f"running-{project}-app"
    image_name = "menu-app:latest" if project == "menu" else "flask-app"
    port_mapping = "" if project == "menu" else "-p 5000:5000"
    
    if action == "start":
        execute_ssh_command(f"docker rm -f {container_name} 2>/dev/null")
        start_cmd = f"docker run -d {port_mapping} --name {container_name} {image_name}"
        if project == "menu":
            start_cmd += " tail -f /dev/null"
        
        container_id = execute_ssh_command(start_cmd).strip()
        
        if container_id:
            st.session_state.app_state[f"{project}_app"]['container_id'] = container_id
            st.session_state.app_state[f"{project}_app"]['container_running'] = True
            st.success(f"{project.capitalize()} container started successfully!")
        else:
            st.error("Failed to start container")
    
    elif action == "stop":
        output = execute_ssh_command(f"docker stop {container_name} && docker rm {container_name}")
        st.session_state.app_state[f"{project}_app"]['container_running'] = False
        st.session_state.app_state[f"{project}_app"]['container_id'] = None
        st.session_state.app_state[f"{project}_app"]['output'] = ""
        if project == "menu":
            st.session_state.app_state['menu_app']['waiting_for_choice'] = False
        st.success(f"{project.capitalize()} container stopped!")

def initialize_menu():
    output = execute_ssh_command("docker exec -i running-menu-app python main.py <<< ''")
    st.session_state.app_state['menu_app']['output'] = output
    st.session_state.app_state['menu_app']['waiting_for_choice'] = True
    st.session_state.app_state['menu_app']['last_choice'] = None

def handle_menu_choice(choice):
    output = execute_ssh_command(f"docker exec -i running-menu-app python main.py <<< '{choice}'")
    st.session_state.app_state['menu_app']['output'] += "\n" + output
    st.session_state.app_state['menu_app']['last_choice'] = choice
    st.session_state.app_state['menu_app']['waiting_for_choice'] = "Enter choice:" in output

def get_dind_logs():
    logs = execute_ssh_command("docker logs dind-test --tail 50")
    st.session_state.app_state['dind']['logs'] = logs
    return logs

def get_nested_containers():
    output = execute_ssh_command("docker exec dind-test docker ps -a --format '{{.Names}}::{{.Status}}'")
    containers = []
    if output:
        for line in output.splitlines():
            if "::" in line:
                name, status = line.split("::")
                containers.append({"name": name, "status": status})
    st.session_state.app_state['dind']['nested_containers'] = containers
    return containers

def run_nested_container(image="hello-world"):
    output = execute_ssh_command(f"docker exec dind-test docker run --rm {image}")
    get_nested_containers()
    return output

def build_apache_image():
    with st.spinner("Building Apache image..."):
        output = execute_ssh_command(
            "cd apache-docker && docker build -t my-apache-server .",
            wait_time=3.0
        )
        st.session_state.app_state['apache']['build_log'] = output
        
        if "Successfully built" in output or "writing image sha256:" in output:
            st.success("✅ Apache image built successfully!")
        else:
            st.error("❌ Apache build failed")
        return output

def get_apache_logs():
    logs = execute_ssh_command("docker logs apache-container --tail 50")
    st.session_state.app_state['apache']['logs'] = logs
    return logs

def get_firefox_logs():
    logs = execute_ssh_command("docker logs firefox-container --tail 50 2>&1")
    st.session_state.app_state['firefox']['logs'] = logs
    return logs

def get_vlc_logs():
    logs = execute_ssh_command("docker logs vlc-container --tail 50 2>&1")
    st.session_state.app_state['vlc']['logs'] = logs
    return logs

def enable_xhost():
    output = execute_ssh_command("xhost +local:docker")
    if "non-network local connections being added to access control list" in output:
        return True
    return False

# Sidebar layout
with st.sidebar:
    st.markdown("""
    <div class="logo">
        <h1 style="color:#4CAF50;">🌐 Multi-Tool Dashboard</h1>
        <p style="color:#aaa; font-size: 0.9em;">All your tools in one place</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Main navigation
    st.session_state.app_state['active_section'] = st.radio(
        "Navigation",
        ["🏠 Home", "🐍 Python Tools", "🟨 JavaScript Tools", "🐳 Docker Projects", "☁️ AWS Cloud"],
        index=0
    )
    
    st.markdown("---")
    
    # Section-specific navigation
    if st.session_state.app_state['active_section'] == "🐍 Python Tools":
        st.markdown('<div class="section-header">Python Projects</div>', unsafe_allow_html=True)
        python_project = st.selectbox(
            "Select Project",
            [
                "Home",
                "RAM Usage Checker",
                "Send Email (Gmail)",
                "Send SMS (Twilio)",
                "Make Call (Twilio)",
                "Send Anonymous Email",
                "Web Scraper",
                "Astrologer LLM",
                "Post on Twitter"
            ]
        )
        st.session_state.app_state['python_project'] = python_project
    
    elif st.session_state.app_state['active_section'] == "🟨 JavaScript Tools":
        st.markdown('<div class="section-header">JavaScript Projects</div>', unsafe_allow_html=True)
        js_project = st.selectbox(
            "Select Project",
            [f"{details['icon']} {name}" for name, details in javascript_projects.items()]
        )
        st.session_state.app_state['js_project'] = js_project
    
    elif st.session_state.app_state['active_section'] == "🐳 Docker Projects":
        st.markdown('<div class="section-header">Docker Projects</div>', unsafe_allow_html=True)
        docker_project = st.selectbox(
            "Select Project",
            ["Menu App", "Flask App", "DinD", "Apache Server", "Firefox", "VLC Media Player"]
        )
        st.session_state.app_state['docker_project'] = docker_project
        
        # Docker SSH Connection
        st.markdown('<div class="section-header">SSH Connection</div>', unsafe_allow_html=True)
        host = st.text_input("Host", "172.28.32.16", key="ssh_host")
        port = st.number_input("Port", 22, 65535, 22, key="ssh_port")
        username = st.text_input("Username", "root", key="ssh_username")
        password = st.text_input("Password", type="password", key="ssh_password")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Connect", key="connect_btn"):
                if test_ssh_connection(host, port, username, password):
                    try:
                        ssh = paramiko.SSHClient()
                        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                        ssh.connect(host, port=port, username=username, password=password)
                        st.session_state.app_state['ssh'] = ssh
                        st.session_state.app_state['connection_status'] = 'connected'
                        st.success("SSH connection established!")
                        
                        docker_version = execute_ssh_command("docker --version")
                        if docker_version:
                            st.info(f"🔹 {docker_version.strip()}")
                    except Exception as e:
                        st.error(f"Failed to establish connection: {str(e)}")
        
        with col2:
            if st.button("Disconnect", key="disconnect_btn") and st.session_state.app_state['ssh']:
                st.session_state.app_state['ssh'].close()
                st.session_state.app_state['ssh'] = None
                st.session_state.app_state['connection_status'] = 'disconnected'
                st.success("Disconnected successfully")
        
        status = st.session_state.app_state['connection_status']
        st.markdown(
            f"<div class='connection-status {status}'>"
            f"Status: {'🟢 Connected' if status == 'connected' else '🔴 Disconnected'}"
            "</div>",
            unsafe_allow_html=True
        )
    
    elif st.session_state.app_state['active_section'] == "☁️ AWS Cloud":
        st.markdown('<div class="section-header">AWS Services</div>', unsafe_allow_html=True)
        aws_service = st.selectbox(
            "Select Service",
            ["EC2 Dashboard", "S3 Uploader"]
        )
        st.session_state.app_state['aws_service'] = aws_service

# Main content area
if st.session_state.app_state['active_section'] == "🏠 Home":
    st.title("🌐 Welcome to Multi-Tool Dashboard")
    st.markdown("""
    <div class="project-card">
        <h3>🚀 All your development tools in one place</h3>
        <p>This dashboard combines multiple tools and projects into a single interface for easy access.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### 🛠️ Available Tools")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="project-card">
            <h4>🐍 Python Tools</h4>
            <ul>
                <li>RAM Usage Checker</li>
                <li>Email/SMS Services</li>
                <li>Web Scraper</li>
                <li>Astrologer LLM</li>
                <li>Twitter Poster</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="project-card">
            <h4>🟨 JavaScript Tools</h4>
            <ul>
                <li>Location Services</li>
                <li>Camera/Photo Tools</li>
                <li>WhatsApp/SMS</li>
                <li>Email Integration</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="project-card">
            <h4>🐳 Docker Projects</h4>
            <ul>
                <li>Menu/Flask Apps</li>
                <li>Docker-in-Docker</li>
                <li>Apache Server</li>
                <li>GUI Applications</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="project-card">
            <h4>☁️ AWS Cloud</h4>
            <ul>
                <li>EC2 Instance Management</li>
                <li>S3 File Uploader</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

# Python Tools Section
elif st.session_state.app_state['active_section'] == "🐍 Python Tools":
    python_project = st.session_state.app_state.get('python_project', 'Home')
    
    if python_project == "RAM Usage Checker":
        st.title("RAM Usage Checker")
        if st.button("Check RAM Usage"):
            x = 1
            y = 2
            z = x + y
            
            st.write("RAM used by x:", sys.getsizeof(x), "bytes")
            st.write("RAM used by y:", sys.getsizeof(y), "bytes")
            st.write("RAM used by z:", sys.getsizeof(z), "bytes")

    elif python_project == "Send Email (Gmail)":
        st.title("Send Email via Gmail")
        
        with st.form("email_form"):
            sender = st.text_input("Sender Email", placeholder="Enter your Gmail address")
            receiver = st.text_input("Receiver Email", placeholder="Enter recipient email")
            password = st.text_input("App Password", type="password", placeholder="Enter your Gmail app password")
            subject = st.text_input("Subject", "Python Email Test")
            message = st.text_area("Message", "Test email using Gmail App Password")
            
            if st.form_submit_button("Send Email"):
                msg = MIMEText(message)
                msg["Subject"] = subject
                msg["From"] = sender
                msg["To"] = receiver
                
                try:
                    with smtplib.SMTP("smtp.gmail.com", 587) as server:
                        server.starttls()
                        server.login(sender, password)
                        server.sendmail(sender, receiver, msg.as_string())
                        st.success("✅ Email sent successfully")
                except Exception as e:
                    st.error(f"Error sending email: {e}")

    elif python_project == "Send SMS (Twilio)":
        st.title("Send SMS via Twilio")
        
        with st.form("sms_form"):
            account_sid = st.text_input("Account SID", placeholder="Enter your Twilio Account SID")
            auth_token = st.text_input("Auth Token", type="password", placeholder="Enter your Twilio Auth Token")
            from_number = st.text_input("From Number", placeholder="Enter your Twilio phone number")
            to_number = st.text_input("To Number", placeholder="Enter recipient phone number")
            message = st.text_area("Message", "Hello! This is a test SMS sent using Python 🐍")
            
            if st.form_submit_button("Send SMS"):
                try:
                    client = Client(account_sid, auth_token)
                    message = client.messages.create(
                        body=message,
                        from_=from_number,
                        to=to_number
                    )
                    st.success(f"Message SID: {message.sid}")
                except Exception as e:
                    st.error(f"Error sending SMS: {e}")

    elif python_project == "Make Call (Twilio)":
        st.title("Make Call via Twilio")
        
        with st.form("call_form"):
            account_sid = st.text_input("Account SID", placeholder="Enter your Twilio Account SID")
            auth_token = st.text_input("Auth Token", type="password", placeholder="Enter your Twilio Auth Token")
            from_number = st.text_input("From Number", placeholder="Enter your Twilio phone number")
            to_number = st.text_input("To Number", placeholder="Enter recipient phone number")
            message = st.text_area("Message to Speak", "Hi, this is a test call from Python. Goodbye!")
            
            if st.form_submit_button("Make Call"):
                try:
                    client = Client(account_sid, auth_token)
                    call = client.calls.create(
                        to=to_number,
                        from_=from_number,
                        twiml=f'<Response><Say>{message}</Say></Response>'
                    )
                    st.success(f"Call SID: {call.sid}")
                except Exception as e:
                    st.error(f"Error making call: {e}")

    elif python_project == "Send Anonymous Email":
        st.title("Send Anonymous Email via SendGrid")
        
        with st.form("anon_email_form"):
            api_key = st.text_input("SendGrid API Key", placeholder="Enter your SendGrid API Key")
            to_email = st.text_input("To Email", placeholder="Enter recipient email")
            subject = st.text_input("Subject", "✅ Anonymous Email via Python")
            message = st.text_area("Message", "This email was sent anonymously using Python and SendGrid!")
            
            if st.form_submit_button("Send Email"):
                url = "https://api.sendgrid.com/v3/mail/send"
                
                headers = {
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }
                
                data = {
                    "personalizations": [{
                        "to": [{"email": to_email}],
                        "subject": subject
                    }],
                    "from": {"email": "anonymous@example.com"},
                    "content": [{
                        "type": "text/plain",
                        "value": message
                    }]
                }
                
                try:
                    response = requests.post(url, headers=headers, data=json.dumps(data), verify=True)
                    if response.status_code == 202:
                        st.success("Email sent successfully!")
                    else:
                        st.error(f"Error: {response.text}")
                except Exception as e:
                    st.error(f"Error sending email: {e}")

    elif python_project == "Web Scraper":
        st.title("Web Scraper")
        
        query = st.text_input("Search Query", "latest AI tools 2025")
        num_results = st.number_input("Number of Results", min_value=1, max_value=20, value=5)
        
        if st.button("Search"):
            st.write(f"Top {num_results} results for '{query}':")
            try:
                for i, result in enumerate(search(query, num_results=num_results), start=1):
                    st.write(f"{i}. {result}")
            except Exception as e:
                st.error(f"Error during search: {e}")

    elif python_project == "Astrologer LLM":
        st.title("🌌 Gemini AstroBot")
        st.write("An AI Astrologer powered by Google's Gemini model. Ask anything about your sign, future, or birth date.")
        
        api_key = st.text_input("Gemini API Key", placeholder="Enter your Gemini API Key", type="password")
        user_input = st.text_area("Ask your question (e.g., 'Tell me about my day, I'm a Leo born on Aug 1')")
        
        if st.button("Get Astrology Insight"):
            if not api_key:
                st.error("Please enter your Gemini API key")
            elif not user_input:
                st.error("Please enter your question")
            else:
                try:
                    gemini = OpenAI(
                        api_key=api_key,
                        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
                    )
                    
                    messages = [
                        {"role": "system", "content": "You are a wise and kind astrologer who gives insights about zodiac signs, birth charts, and life advice in a poetic and calming tone."},
                        {"role": "user", "content": user_input}
                    ]
                    
                    response = gemini.chat.completions.create(
                        model="gemini-2.5-flash",
                        messages=messages
                    )
                    
                    st.write(response.choices[0].message.content)
                except Exception as e:
                    st.error(f"Oops, something went wrong: {e}")

    elif python_project == "Post on Twitter":
        st.title("Post on Twitter")
        
        with st.form("twitter_form"):
            consumer_key = st.text_input("Consumer Key", placeholder="Enter your Twitter Consumer Key")
            consumer_secret = st.text_input("Consumer Secret", type="password", placeholder="Enter your Twitter Consumer Secret")
            access_token = st.text_input("Access Token", placeholder="Enter your Twitter Access Token")
            access_token_secret = st.text_input("Access Token Secret", type="password", placeholder="Enter your Twitter Access Token Secret")
            tweet_text = st.text_area("Tweet Content", "Tweeting from Python ✅ #MyFirstTweet")
            
            if st.form_submit_button("Post Tweet"):
                try:
                    client = tweepy.Client(
                        consumer_key=consumer_key,
                        consumer_secret=consumer_secret,
                        access_token=access_token,
                        access_token_secret=access_token_secret
                    )
                    
                    response = client.create_tweet(text=tweet_text)
                    st.success(f"Tweet posted successfully! Tweet ID: {response.data['id']}")
                except Exception as e:
                    st.error(f"Error posting tweet: {e}")

# JavaScript Tools Section
elif st.session_state.app_state['active_section'] == "🟨 JavaScript Tools":
    js_project = st.session_state.app_state.get('js_project', None)
    
    if js_project:
        selected_js_project = next(
            (name for name in javascript_projects 
             if f"{javascript_projects[name]['icon']} {name}" == js_project),
            None
        )
        
        if selected_js_project:
            project_details = javascript_projects[selected_js_project]
            st.title(f"{project_details['icon']} {selected_js_project}")
            st.write(project_details['description'])
            
            if project_details.get('type') == 'node':
                if st.button(f"Run {selected_js_project}"):
                    try:
                        process = subprocess.Popen(
                            ['node', project_details['path']],
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE,
                            text=True
                        )
                        stdout, stderr = process.communicate()
                        
                        st.text_area("Command Output", stdout, height=200)
                        if stderr:
                            st.error(f"Error: {stderr}")
                    except Exception as e:
                        st.error(f"Error running Node.js script: {e}")
            else:
                if st.button(f"Open {selected_js_project}"):
                    try:
                        if not os.path.exists(project_details['path']):
                            st.error(f"File not found at: {project_details['path']}")
                        else:
                            webbrowser.open(f"file://{project_details['path']}")
                            st.success(f"{selected_js_project} should now be open in your browser!")
                    except Exception as e:
                        st.error(f"Error opening file: {e}")

# Docker Projects Section
elif st.session_state.app_state['active_section'] == "🐳 Docker Projects":
    docker_project = st.session_state.app_state.get('docker_project', 'Menu App')
    
    if docker_project == "Menu App":
        st.header("📋 Menu App Management")
        
        with st.container():
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🛠️ Docker Image")
                if st.button("Rebuild Image", key="rebuild_menu"):
                    with st.spinner("Building Docker image (this may take a minute)..."):
                        build_log = execute_ssh_command(
                            "cd menu-app && docker build --no-cache -t menu-app:latest .",
                            wait_time=3.0
                        )
                        st.session_state.app_state['menu_app']['build_log'] = build_log
                        
                        if "Successfully built" in build_log or "writing image sha256:" in build_log:
                            st.success("✅ Image built successfully!")
                        else:
                            st.error("❌ Build failed")
                
                if st.session_state.app_state['menu_app']['build_log']:
                    if st.expander("View Build Log", key="menu_build_log"):
                        st.code(st.session_state.app_state['menu_app']['build_log'])
            
            with col2:
                st.subheader("📦 Container Control")
                if not st.session_state.app_state['menu_app']['container_running']:
                    if st.button("▶️ Start Container", key="start_menu"):
                        manage_container("menu", "start")
                else:
                    if st.button("⏹️ Stop Container", key="stop_menu"):
                        manage_container("menu", "stop")
        
        st.markdown("---")
        st.header("💬 Menu Interaction")
        
        if st.session_state.app_state['menu_app']['container_running']:
            if st.button("🔄 Initialize Menu", key="init_menu") or st.session_state.app_state['menu_app']['output']:
                if not st.session_state.app_state['menu_app']['output']:
                    initialize_menu()
            
            if st.session_state.app_state['menu_app']['output']:
                st.subheader("Menu Output")
                st.markdown(
                    f"<div class='project-card'><div class='log-output'>{st.session_state.app_state['menu_app']['output']}</div></div>",
                    unsafe_allow_html=True
                )
                
                if st.session_state.app_state['menu_app']['waiting_for_choice']:
                    with st.container():
                        st.markdown('<div class="menu-choice-box">', unsafe_allow_html=True)
                        choice = st.selectbox(
                            "Select an option:",
                            ["", "1", "2", "3"],
                            key="menu_choice"
                        )
                        if choice:
                            handle_menu_choice(choice)
                            st.rerun()
                        st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.warning("Please start the container to interact with the menu")

    elif docker_project == "Flask App":
        st.header("🌐 Flask App Management")
        
        with st.container():
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🛠️ Docker Image")
                if st.button("Rebuild Image", key="rebuild_flask"):
                    with st.spinner("Building Flask image (this may take a minute)..."):
                        build_log = execute_ssh_command(
                            "cd flaskapp && docker build --no-cache -t flask-app .",
                            wait_time=3.0
                        )
                        st.session_state.app_state['flask_app']['build_log'] = build_log
                        
                        if "Successfully built" in build_log or "writing image sha256:" in build_log:
                            st.success("✅ Image built successfully!")
                        else:
                            st.error("❌ Build failed")
                
                if st.session_state.app_state['flask_app']['build_log']:
                    if st.expander("View Build Log", key="flask_build_log"):
                        st.code(st.session_state.app_state['flask_app']['build_log'])
            
            with col2:
                st.subheader("📦 Container Control")
                if not st.session_state.app_state['flask_app']['container_running']:
                    if st.button("▶️ Start Container", key="start_flask"):
                        manage_container("flask", "start")
                else:
                    if st.button("⏹️ Stop Container", key="stop_flask"):
                        manage_container("flask", "stop")
        
        st.markdown("---")
        st.header("🌍 Flask App Interaction")
        
        if st.session_state.app_state['flask_app']['container_running']:
            flask_url = f"http://{host}:5000"
            st.session_state.app_state['flask_app']['flask_url'] = flask_url
            
            st.subheader("Application Access")
            st.markdown(f"""
            The Flask application should be available at:  
            🔗 [{flask_url}]({flask_url})
            """)
            
            if st.button("🔄 Test Connection", key="test_flask"):
                try:
                    response = requests.get(flask_url, timeout=5)
                    if response.status_code == 200:
                        st.success(f"✅ Success! Response: {response.text}")
                    else:
                        st.error(f"⚠️ Received status code: {response.status_code}")
                except Exception as e:
                    st.error(f"❌ Connection failed: {str(e)}")
            
            if st.button("📜 Show Container Logs", key="flask_logs"):
                logs = execute_ssh_command("docker logs running-flask-app", wait_time=1.0)
                st.subheader("Container Logs")
                st.markdown(f"<div class='log-output'>{logs}</div>", unsafe_allow_html=True)
        else:
            st.warning("Please start the container to access the Flask application")

    elif docker_project == "DinD":
        st.header("🐳 Docker-in-Docker (DinD) Management")
        
        with st.container():
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("📦 DinD Container")
                if not st.session_state.app_state['dind']['container_running']:
                    if st.button("▶️ Start DinD", key="start_dind"):
                        manage_container("dind", "start")
                else:
                    if st.button("⏹️ Stop DinD", key="stop_dind"):
                        manage_container("dind", "stop")
            
            with col2:
                st.subheader("ℹ️ DinD Info")
                st.markdown("""
                DinD allows you to run Docker inside a Docker container.
                **Privileged mode is required** for DinD to work properly.
                """)
        
        if st.session_state.app_state['dind']['container_running']:
            st.markdown("---")
            st.header("🔧 DinD Operations")
            
            if st.button("🔄 Refresh Container List", key="refresh_dind"):
                get_nested_containers()
            
            if st.session_state.app_state['dind']['nested_containers']:
                st.subheader("Nested Containers")
                for container in st.session_state.app_state['dind']['nested_containers']:
                    st.markdown(f"- `{container['name']}`: {container['status']}")
            else:
                st.info("No nested containers running")
            
            st.markdown("---")
            st.subheader("Run Nested Container")
            
            col1, col2 = st.columns(2)
            with col1:
                image_name = st.text_input("Image name", "hello-world", key="dind_image")
            with col2:
                st.markdown("<div style='height: 30px'></div>", unsafe_allow_html=True)
                if st.button("🚀 Run Container", key="run_nested"):
                    with st.spinner(f"Running {image_name} inside DinD..."):
                        output = run_nested_container(image_name)
                        st.session_state.app_state['dind']['logs'] = output
                        st.rerun()
            
            st.markdown("---")
            st.subheader("DinD Logs")
            if st.button("📜 Get DinD Logs", key="get_dind_logs"):
                logs = get_dind_logs()
                st.markdown(f"<div class='log-output'>{logs}</div>", unsafe_allow_html=True)
            elif st.session_state.app_state['dind']['logs']:
                st.markdown(f"<div class='log-output'>{st.session_state.app_state['dind']['logs']}</div>", unsafe_allow_html=True)
        
        st.markdown("---")
        st.subheader("Common DinD Commands")
        st.markdown("""
        <div class="command-box">
        <strong># Get Docker version inside DinD</strong><br>
        docker exec dind-test docker --version
        </div>
        
        <div class="command-box">
        <strong># List containers inside DinD</strong><br>
        docker exec dind-test docker ps -a
        </div>
        
        <div class="command-box">
        <strong># Run a container inside DinD</strong><br>
        docker exec dind-test docker run --rm hello-world
        </div>
        """, unsafe_allow_html=True)

    elif docker_project == "Apache Server":
        st.header("🌐 Apache Server Management")
        
        with st.container():
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🛠️ Docker Image")
                if st.button("Rebuild Image", key="rebuild_apache"):
                    build_log = build_apache_image()
                    st.session_state.app_state['apache']['build_log'] = build_log
                
                if st.session_state.app_state['apache']['build_log']:
                    if st.expander("View Build Log", key="apache_build_log"):
                        st.code(st.session_state.app_state['apache']['build_log'])
            
            with col2:
                st.subheader("📦 Container Control")
                if not st.session_state.app_state['apache']['container_running']:
                    port = st.number_input(
                        "Host Port",
                        min_value=1024,
                        max_value=65535,
                        value=8090,
                        key="apache_port",
                        help="Port to map to container's port 80"
                    )
                    st.session_state.app_state['apache']['port'] = port
                    
                    if st.button("▶️ Start Apache", key="start_apache"):
                        manage_container("apache", "start")
                else:
                    if st.button("⏹️ Stop Apache", key="stop_apache"):
                        manage_container("apache", "stop")
        
        st.markdown("---")
        
        if st.session_state.app_state['apache']['container_running']:
            apache_url = st.session_state.app_state['apache']['url']
            
            st.subheader("Apache Server Access")
            st.markdown(f"""
            The Apache server should be available at:  
            🔗 [{apache_url}]({apache_url})
            """)
            
            if st.button("🔄 Test Connection", key="test_apache"):
                try:
                    response = requests.get(apache_url, timeout=5)
                    if response.status_code == 200:
                        st.success(f"✅ Success! Status: {response.status_code}")
                    else:
                        st.error(f"⚠️ Received status code: {response.status_code}")
                except Exception as e:
                    st.error(f"❌ Connection failed: {str(e)}")
            
            if st.button("📜 Show Container Logs", key="apache_logs"):
                logs = get_apache_logs()
                st.subheader("Apache Logs")
                st.markdown(f"<div class='log-output'>{logs}</div>", unsafe_allow_html=True)
        else:
            st.warning("Please start the Apache container to access the server")

    elif docker_project == "Firefox":
        st.header("🦊 Firefox Browser Management")
        
        with st.container():
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("ℹ️ X11 Configuration")
                if not st.session_state.app_state['firefox']['xhost_enabled']:
                    if st.button("🔓 Enable X11 Forwarding", key="enable_xhost"):
                        if enable_xhost():
                            st.session_state.app_state['firefox']['xhost_enabled'] = True
                            st.success("X11 forwarding enabled!")
                        else:
                            st.error("Failed to enable X11 forwarding")
                else:
                    st.success("X11 forwarding is enabled")
            
            with col2:
                st.subheader("📦 Container Control")
                if not st.session_state.app_state['firefox']['container_running']:
                    if st.button("▶️ Start Firefox", key="start_firefox"):
                        manage_container("firefox", "start")
                else:
                    if st.button("⏹️ Stop Firefox", key="stop_firefox"):
                        manage_container("firefox", "stop")
        
        st.markdown("---")
        
        if st.session_state.app_state['firefox']['container_running']:
            st.subheader("Firefox Browser")
            st.markdown("""
            Firefox should now be running on your RHEL9 desktop.
            Check your desktop environment for the Firefox window.
            """)
            
            if st.button("📜 Show Container Logs", key="firefox_logs"):
                logs = get_firefox_logs()
                st.subheader("Firefox Logs")
                st.markdown(f"<div class='log-output'>{logs}</div>", unsafe_allow_html=True)
        else:
            st.warning("Please start the Firefox container to launch the browser")

    elif docker_project == "VLC Media Player":
        st.header("🎬 VLC Media Player Management")
        
        with st.container():
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("ℹ️ X11 Configuration")
                if not st.session_state.app_state['vlc']['xhost_enabled']:
                    if st.button("🔓 Enable X11 Forwarding", key="enable_xhost_vlc"):
                        if enable_xhost():
                            st.session_state.app_state['vlc']['xhost_enabled'] = True
                            st.success("X11 forwarding enabled!")
                        else:
                            st.error("Failed to enable X11 forwarding")
                else:
                    st.success("X11 forwarding is enabled")
            
            with col2:
                st.subheader("📦 Container Control")
                if not st.session_state.app_state['vlc']['container_running']:
                    if st.button("▶️ Start VLC", key="start_vlc"):
                        manage_container("vlc", "start")
                else:
                    if st.button("⏹️ Stop VLC", key="stop_vlc"):
                        manage_container("vlc", "stop")
        
        st.markdown("---")
        
        if st.session_state.app_state['vlc']['container_running']:
            st.subheader("VLC Media Player")
            st.markdown("""
            VLC Media Player should now be running on your RHEL9 desktop.
            Check your desktop environment for the VLC window.
            """)
            
            if st.button("📜 Show Container Logs", key="vlc_logs"):
                logs = get_vlc_logs()
                st.subheader("VLC Logs")
                st.markdown(f"<div class='log-output'>{logs}</div>", unsafe_allow_html=True)
        else:
            st.warning("Please start the VLC container to launch the media player")

# AWS Cloud Section
elif st.session_state.app_state['active_section'] == "☁️ AWS Cloud":
    aws_service = st.session_state.app_state.get('aws_service', 'EC2 Dashboard')
    
    if aws_service == "EC2 Dashboard":
        st.title("🚀 AWS EC2 Automation Dashboard")
        st.markdown("""
        <div class="aws-card">
            <p>Manage your EC2 instances directly from this dashboard.</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Initialize EC2 resource
        ec2 = boto3.resource('ec2', region_name='ap-south-1')
        
        # Launch EC2 Instance
        if st.button("🟢 Launch EC2 Instance"):
            st.write("Launching EC2 instance... please wait ⏳")
            try:
                instance = ec2.create_instances(
                    ImageId='ami-0d0ad8bb301edb745',
                    MinCount=1,
                    MaxCount=1,
                    InstanceType='t2.micro',
                    KeyName='ansible',
                )[0]

                instance.wait_until_running()
                instance.reload()

                st.session_state.app_state['ec2_instance_id'] = instance.id
                st.session_state.app_state['ec2_public_ip'] = instance.public_ip_address

                st.success(f"✅ Instance Launched Successfully! ID: {instance.id}")
                st.info(f"🌐 Public IP: {instance.public_ip_address}")
            except Exception as e:
                st.error(f"❌ Error launching instance: {e}")
        
        # Terminate EC2 Instance
        if st.button("🔴 Terminate EC2 Instance"):
            if st.session_state.app_state['ec2_instance_id']:
                st.write(f"Terminating Instance ID: {st.session_state.app_state['ec2_instance_id']}")
                try:
                    instance = ec2.Instance(st.session_state.app_state['ec2_instance_id'])
                    instance.terminate()
                    instance.wait_until_terminated()
                    st.success("✅ Instance Terminated")
                    st.session_state.app_state['ec2_instance_id'] = None
                    st.session_state.app_state['ec2_public_ip'] = None
                except Exception as e:
                    st.error(f"❌ Error terminating instance: {e}")
            else:
                st.warning("⚠️ No instance to terminate.")
        
        # Instance status
        if st.session_state.app_state['ec2_instance_id']:
            st.markdown("""
            <div class="aws-card">
                <h4>Current Instance</h4>
                <p><strong>Instance ID:</strong> {}</p>
                <p><strong>Public IP:</strong> {}</p>
            </div>
            """.format(
                st.session_state.app_state['ec2_instance_id'],
                st.session_state.app_state['ec2_public_ip'] or "Not available"
            ), unsafe_allow_html=True)
    
    elif aws_service == "S3 Uploader":
        st.title("📤 Upload Files to AWS S3")
        st.markdown("""
        <div class="s3-card">
            <p>A simple app to upload files directly to your Amazon S3 bucket.</p>
        </div>
        """, unsafe_allow_html=True)
        
        # S3 configuration
        BUCKET_NAME = 'rahul-streamlit-uploader'
        REGION = 'ap-south-1'
        
        # Initialize Boto3 client
        s3 = boto3.client('s3', region_name=REGION)
        
        uploaded_file = st.file_uploader("Choose a file", type=None)
        
        if uploaded_file is not None:
            try:
                # Upload file to S3
                s3.upload_fileobj(uploaded_file, BUCKET_NAME, uploaded_file.name)
                st.success(f"✅ File '{uploaded_file.name}' uploaded to S3 bucket '{BUCKET_NAME}'!")
                file_url = f"https://{BUCKET_NAME}.s3.{REGION}.amazonaws.com/{uploaded_file.name}"
                st.markdown(f"🔗 [View File in S3]({file_url})")
            except NoCredentialsError:
                st.error("❌ AWS credentials not found. Please configure them properly.")
            except Exception as e:
                st.error(f"❌ Upload failed: {e}")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; font-size: 0.9em; margin-top: 30px;">
    Multi-Tool Dashboard • Created by Rahul Saini • Under guidance of Vimal Daga Sir
</div>
""", unsafe_allow_html=True)