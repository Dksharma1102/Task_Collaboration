import streamlit as st
import paramiko
import os
import subprocess
from io import StringIO

# Page configuration
st.set_page_config(
    page_title="DevOps Task Manager (SSH)",
    page_icon="🛠️",
    layout="wide"
)

# CSS styling
st.markdown("""
<style>
    .title {
        font-size: 2.5em;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 30px;
    }
    .header {
        font-size: 1.8em;
        color: #2ca02c;
        margin-top: 20px;
        margin-bottom: 15px;
    }
    .task-button {
        width: 100%;
        margin-bottom: 10px;
        padding: 10px;
        border-radius: 5px;
        text-align: left;
    }
    .command-output {
        background-color: #f0f0f0;
        padding: 15px;
        border-radius: 5px;
        margin-top: 10px;
        font-family: monospace;
        white-space: pre-wrap;
        max-height: 300px;
        overflow-y: auto;
    }
    .warning {
        color: #ff7f0e;
        font-weight: bold;
    }
    .danger {
        color: #d62728;
        font-weight: bold;
    }
    .ssh-connection {
        background-color: #e6f7ff;
        padding: 15px;
        border-radius: 5px;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'docker_installed' not in st.session_state:
    st.session_state.docker_installed = None
if 'kubectl_installed' not in st.session_state:
    st.session_state.kubectl_installed = None
if 'ssh_client' not in st.session_state:
    st.session_state.ssh_client = None
if 'ssh_connected' not in st.session_state:
    st.session_state.ssh_connected = False

# Function to establish SSH connection
def connect_ssh(hostname, port, username, password=None, key_file=None):
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        if password:
            client.connect(hostname, port=port, username=username, password=password)
        elif key_file:
            key = paramiko.RSAKey.from_private_key_file(key_file)
            client.connect(hostname, port=port, username=username, pkey=key)
        else:
            return None, "Please provide either password or key file"
        
        st.session_state.ssh_client = client
        st.session_state.ssh_connected = True
        return client, "SSH connection established successfully!"
    except Exception as e:
        return None, f"SSH connection failed: {str(e)}"

# Function to execute commands over SSH
def execute_ssh_command(command):
    if not st.session_state.ssh_connected or not st.session_state.ssh_client:
        return "Error: Not connected to SSH server"
    
    try:
        stdin, stdout, stderr = st.session_state.ssh_client.exec_command(command)
        output = stdout.read().decode('utf-8')
        error = stderr.read().decode('utf-8')
        
        if error:
            return f"Error: {error}"
        return output if output else "Command executed successfully!"
    except Exception as e:
        return f"SSH command execution failed: {str(e)}"

# Main title
st.markdown('<p class="title">DevOps Task Manager (SSH)</p>', unsafe_allow_html=True)

# SSH Connection Section
st.markdown('<p class="header">SSH Connection</p>', unsafe_allow_html=True)

with st.expander("SSH Connection Settings", expanded=not st.session_state.ssh_connected):
    col1, col2 = st.columns(2)
    with col1:
        hostname = st.text_input("Hostname", value="localhost")
        port = st.number_input("Port", value=22, min_value=1, max_value=65535)
        username = st.text_input("Username", value="root")
    
    with col2:
        auth_method = st.radio("Authentication Method", ["Password", "SSH Key"])
        
        if auth_method == "Password":
            password = st.text_input("Password", type="password")
            key_file = None
        else:
            key_file = st.text_input("Path to SSH Private Key", value="~/.ssh/id_rsa")
            password = None
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Connect"):
            if auth_method == "Password" and not password:
                st.error("Please enter a password")
            elif auth_method == "SSH Key" and not key_file:
                st.error("Please provide path to SSH key")
            else:
                # Expand the tilde in the key file path
                if key_file:
                    key_file = os.path.expanduser(key_file)
                
                client, message = connect_ssh(hostname, port, username, password, key_file)
                if client:
                    st.success(message)
                else:
                    st.error(message)
    
    with col2:
        if st.button("Disconnect") and st.session_state.ssh_connected:
            st.session_state.ssh_client.close()
            st.session_state.ssh_client = None
            st.session_state.ssh_connected = False
            st.success("Disconnected from SSH server")

# Show connection status
if st.session_state.ssh_connected:
    st.markdown(f"""
    <div class="ssh-connection">
        <strong>Connected to:</strong> {username}@{hostname}:{port}<br>
        <strong>Status:</strong> <span style="color:green">Connected</span>
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <div class="ssh-connection">
        <strong>Status:</strong> <span style="color:red">Not Connected</span>
    </div>
    """, unsafe_allow_html=True)

# Create tabs
tab1, tab2, tab3 = st.tabs(["Linux Tasks", "Docker Tasks", "Kubernetes Tasks"])

# Linux Tasks Tab
with tab1:
    st.markdown('<p class="header">Linux System Tasks</p>', unsafe_allow_html=True)

    linux_tasks = {
        "1. 🖥️  System Information": "uname -a",
        "2. 💽 Disk Space Usage": "df -h",
        "3. 🧠 Memory Usage": "free -h",
        "4. 🔥 CPU Information": "lscpu",
        "5. ⏳ Uptime": "uptime",
        "6. 📂 List Files in Directory": "ls -l",
        "7. 🔍 Find Files": "find . -name '*.txt'",
        "8. 📊 Disk Usage of Directory": "du -sh",
        "9. 🔄 Process Status": "ps aux",
        "10. 🎚️ Top Processes": "top -b -n 1 | head -n 20",
        "11. 🌐 Network Interfaces": "ifconfig || ip a",
        "12. 🚦 Network Connections": "netstat -tuln",
        "13. 📡 Ping a Host": "ping -c 4 google.com",
        "14. 🛣️ Trace Route": "traceroute google.com",
        "15. 📦 Installed Packages": "dpkg --list || rpm -qa",
        "16. 🔄 Update Package List": "sudo apt update || sudo yum check-update",
        "17. ⬆️ Upgrade Packages": "sudo apt upgrade -y || sudo yum update -y",
        "18. 🧹 Clean Package Cache": "sudo apt autoremove || sudo yum clean all",
        "19. 🔍 Search for Package": "apt search || yum search",
        "20. 📂 Create Directory": "mkdir new_directory",
        "21. 📝 Create File": "touch new_file.txt",
        "22. ✏️ Edit File (nano)": "nano file.txt",
        "23. 📄 View File Content": "cat file.txt",
        "24. 🔎 Search in Files": "grep 'pattern' *.txt",
        "25. 📤 Compress Files": "tar -czvf archive.tar.gz files/",
        "26. 📥 Extract Files": "tar -xzvf archive.tar.gz",
        "27. 🔄 Copy Files": "cp source.txt destination.txt",
        "28. 🗑️ Remove File": "rm file.txt",
        "29. 📦 Install Software": "sudo apt install package || sudo yum install package",
        "30. 🗑️ Remove Software": "sudo apt remove package || sudo yum remove package",
        "31. 👤 User Information": "id",
        "32. 👥 List Users": "cat /etc/passwd",
        "33. 🔑 Change Permissions": "chmod 755 file.sh",
        "34. 👑 Change Ownership": "sudo chown user:group file",
        "35. 🔄 System Reboot": "sudo reboot",
        "36. 💾 List Physical Volumes": "sudo pvdisplay",
        "37. 💽 List Volume Groups": "sudo vgdisplay",
        "38. 🗂️ List Logical Volumes": "sudo lvdisplay",
        "39. ➕ Create Physical Volume": "sudo pvcreate /dev/sdX",
        "40. ➕ Create Volume Group": "sudo vgcreate vg_name /dev/sdX",
        "41. ➕ Create Logical Volume": "sudo lvcreate -L 10G -n lv_name vg_name",
        "42. 🔄 Extend Logical Volume": "sudo lvextend -L +5G /dev/vg_name/lv_name",
        "43. 🔄 Resize Filesystem": "sudo resize2fs /dev/vg_name/lv_name",
        "44. 🔄 Reduce Logical Volume": "sudo lvreduce -L -5G /dev/vg_name/lv_name",
        "45. 🗑️ Remove Logical Volume": "sudo lvremove /dev/vg_name/lv_name",
        "46. 🗑️ Remove Volume Group": "sudo vgremove vg_name",
        "47. 🗑️ Remove Physical Volume": "sudo pvremove /dev/sdX",
        "48. 🔄 Activate Volume Group": "sudo vgchange -a y vg_name",
        "49. 🔄 Deactivate Volume Group": "sudo vgchange -a n vg_name",
        "50. 📊 Check LVM Status": "sudo lvmdiskscan"
    }

    selected_linux_task = st.selectbox("Select a Linux task:", list(linux_tasks.keys()))

    # Special handling for LVM commands that need device names
    lvm_commands_needing_input = [
        "sudo pvcreate /dev/sdX",
        "sudo vgcreate vg_name /dev/sdX",
        "sudo lvcreate -L 10G -n lv_name vg_name",
        "sudo lvextend -L +5G /dev/vg_name/lv_name",
        "sudo resize2fs /dev/vg_name/lv_name",
        "sudo lvreduce -L -5G /dev/vg_name/lv_name",
        "sudo lvremove /dev/vg_name/lv_name",
        "sudo vgremove vg_name",
        "sudo pvremove /dev/sdX",
        "sudo vgchange -a y vg_name",
        "sudo vgchange -a n vg_name"
    ]

    command = linux_tasks[selected_linux_task]
    if any(cmd in command for cmd in lvm_commands_needing_input):
        st.warning("This LVM command requires additional input. Replace placeholders like /dev/sdX, vg_name, or lv_name with your actual values.")
        modified_command = st.text_input("Modify the command with your values:", value=command)
        command = modified_command

    if st.button("Execute Linux Task"):
        if not st.session_state.ssh_connected:
            st.error("Please connect to SSH server first")
        else:
            st.markdown(f"**Command:** `{command}`")
            st.markdown("**Output:**")
            output = execute_ssh_command(command)
            st.markdown(f'<div class="command-output">{output}</div>', unsafe_allow_html=True)

# Docker Tasks Tab
with tab2:
    st.markdown('<p class="header">Docker Tasks</p>', unsafe_allow_html=True)

    if st.session_state.docker_installed is None:
        st.write("Is Docker installed on the remote system?")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Yes, Docker is installed"):
                st.session_state.docker_installed = True
        with col2:
            if st.button("No, Docker is not installed"):
                st.session_state.docker_installed = False
                st.warning("Docker tasks will not be available as Docker is not installed.")

    if st.session_state.docker_installed:
        docker_tasks = {
            "1. 📦 Pull an Image": "docker pull",
            "2. 🖥️ Run an Image (Interactive Mode)": "docker run -it",
            "3. 👻 Run an Image (Detached Mode)": "docker run -d",
            "4. ▶️ Start a Container": "docker start",
            "5. 🔌 Attach to a Container": "docker attach",
            "6. ⏹️ Stop a Container": "docker stop",
            "7. 📦 Show All Containers": "docker ps -a",
            "8. 🖼️ Show All Images": "docker images",
            "9. 🚚 Show Running Containers": "docker ps",
            "10. 🗑️ Delete a Container": "docker rm",
            "11. 🧹 Delete an Image": "docker rmi",
            "12. 🗑️ Delete ALL Containers": "docker rm -f $(docker ps -aq)",
            "13. 🧼 Delete ALL Images": "docker rmi -f $(docker images -q)",
            "14. 🔄 Restart Docker Service": "sudo systemctl restart docker",
            "15. ℹ️ Docker System Info": "docker info"
        }

        selected_docker_task = st.selectbox("Select a Docker task:", list(docker_tasks.keys()))

        # Additional input fields for certain commands
        if "pull" in docker_tasks[selected_docker_task] or "run" in docker_tasks[selected_docker_task] or "start" in docker_tasks[selected_docker_task] or "attach" in docker_tasks[selected_docker_task] or "stop" in docker_tasks[selected_docker_task] or "rm" in docker_tasks[selected_docker_task] or "rmi" in docker_tasks[selected_docker_task]:
            image_name = st.text_input("Enter image/container name:")
            if image_name:
                docker_command = f"{docker_tasks[selected_docker_task]} {image_name}"
            else:
                docker_command = docker_tasks[selected_docker_task]
        else:
            docker_command = docker_tasks[selected_docker_task]

        if st.button("Execute Docker Task"):
            if not st.session_state.ssh_connected:
                st.error("Please connect to SSH server first")
            else:
                if ("rm -f" in docker_command or "rmi -f" in docker_command) and not st.checkbox("I understand this will delete ALL containers/images"):
                    st.error("Please confirm you want to delete ALL containers/images")
                else:
                    st.markdown(f"**Command:** `{docker_command}`")
                    st.markdown("**Output:**")
                    output = execute_ssh_command(docker_command)
                    st.markdown(f'<div class="command-output">{output}</div>', unsafe_allow_html=True)

# Kubernetes Tasks Tab
with tab3:
    st.markdown('<p class="header">Kubernetes Tasks</p>', unsafe_allow_html=True)

    if st.session_state.kubectl_installed is None:
        st.write("Is kubectl installed on the remote system?")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Yes, kubectl is installed", key="kubectl_yes"):
                st.session_state.kubectl_installed = True
        with col2:
            if st.button("No, kubectl is not installed", key="kubectl_no"):
                st.session_state.kubectl_installed = False
                st.warning("Kubernetes tasks will not be available as kubectl is not installed.")

    if st.session_state.kubectl_installed:
        k8s_tasks = {
            "1. 🚚 Get Nodes": "kubectl get nodes",
            "2. 📦 Get Pods (all namespaces)": "kubectl get pods --all-namespaces",
            "3. 🏗️ Get Deployments": "kubectl get deployments",
            "4. 🛍️ Get Services": "kubectl get services",
            "5. 📦 Describe Pod": "kubectl describe pod",
            "6. 🏗️ Describe Deployment": "kubectl describe deployment",
            "7. 🛍️ Describe Service": "kubectl describe service",
            "8. 📜 Get Pod Logs": "kubectl logs",
            "9. 🖥️ Exec into Pod": "kubectl exec -it",
            "10. 🆕 Create Resource from YAML": "kubectl apply -f",
            "11. 🗑️ Delete Resource from YAML": "kubectl delete -f",
            "12. 🆕 Create Deployment": "kubectl create deployment",
            "13. 🗑️ Delete Deployment": "kubectl delete deployment",
            "14. 🔄 Scale Deployment": "kubectl scale deployment",
            "15. 🔄 Rollout Restart Deployment": "kubectl rollout restart deployment",
            "16. ⏪ Rollback Deployment": "kubectl rollout undo deployment",
            "17. ℹ️ Cluster Info": "kubectl cluster-info",
            "18. 🔄 Get Events": "kubectl get events",
            "19. 📦 Get All Resources": "kubectl get all",
            "20. 🏷️ Get Resources with Labels": "kubectl get pods --show-labels",
            "21. 🏷️ Label a Resource": "kubectl label",
            "22. 🏷️ Annotate a Resource": "kubectl annotate",
            "23. 📦 Port Forward to Pod": "kubectl port-forward",
            "24. 🔄 Get API Resources": "kubectl api-resources",
            "25. 📚 Get API Versions": "kubectl api-versions"
        }

        selected_k8s_task = st.selectbox("Select a Kubernetes task:", list(k8s_tasks.keys()))

        # Additional input fields for certain commands
        if "describe" in k8s_tasks[selected_k8s_task] or "logs" in k8s_tasks[selected_k8s_task] or "exec" in k8s_tasks[selected_k8s_task] or "delete" in k8s_tasks[selected_k8s_task] or "scale" in k8s_tasks[selected_k8s_task] or "rollout" in k8s_tasks[selected_k8s_task] or "label" in k8s_tasks[selected_k8s_task] or "annotate" in k8s_tasks[selected_k8s_task] or "port-forward" in k8s_tasks[selected_k8s_task]:
            resource_name = st.text_input("Enter resource name:")
            if resource_name:
                k8s_command = f"{k8s_tasks[selected_k8s_task]} {resource_name}"
            else:
                k8s_command = k8s_tasks[selected_k8s_task]
        elif "apply" in k8s_tasks[selected_k8s_task] or "create" in k8s_tasks[selected_k8s_task]:
            file_name = st.text_input("Enter YAML file name:")
            if file_name:
                k8s_command = f"{k8s_tasks[selected_k8s_task]} {file_name}"
            else:
                k8s_command = k8s_tasks[selected_k8s_task]
        else:
            k8s_command = k8s_tasks[selected_k8s_task]

        if st.button("Execute Kubernetes Task"):
            if not st.session_state.ssh_connected:
                st.error("Please connect to SSH server first")
            else:
                st.markdown(f"**Command:** `{k8s_command}`")
                st.markdown("**Output:**")
                output = execute_ssh_command(k8s_command)
                st.markdown(f'<div class="command-output">{output}</div>', unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("### ℹ️ About")
st.markdown("This DevOps Task Manager helps you execute common Linux, Docker, and Kubernetes commands on a remote system through SSH.")