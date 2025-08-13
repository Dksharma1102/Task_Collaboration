# Add this to your dashboard.py
# linkedin_showcase.py
import streamlit as st
from io import BytesIO
import qrcode
# Function to display LinkedIn task showcase
def linkedin_task_showcase():
    st.header("📌 Task LinkedIn Show")
    st.markdown("Select a task to view its LinkedIn showcase post")
    
    # Organized tasks by category
    task_categories = {
        "Python Tasks": {
            "Send an Email": "https://www.linkedin.com/posts/deekshantsharma_python-streamlit-twilio-activity-7348255912475676672-TyYi",
            "Send an SMS": "https://www.linkedin.com/posts/deekshantsharma_hirex2025-thecreatorprogram-experientialhiring-activity-7348653060803416066-s_Bi",
            "Make a Phone Call": "https://www.linkedin.com/posts/deekshantsharma_hirex2025-thecreatorprogram-experientialhiring-activity-7348653060803416066-s_Bi",
            "Post on LinkedIn": "https://www.linkedin.com/posts/deekshantsharma_hirex2025-thecreatorprogram-experientialhiring-activity-7348653060803416066-s_Bi",
            "Post on Twitter (X)": "https://www.linkedin.com/posts/deekshantsharma_hirex2025-thecreatorprogram-experientialhiring-activity-7348653060803416066-s_Bi",
            "Post on Facebook": "https://www.linkedin.com/posts/deekshantsharma_hirex2025-thecreatorprogram-experientialhiring-activity-7348653060803416066-s_Bi",
            "Post on Instagram": "https://www.linkedin.com/posts/deekshantsharma_hirex2025-thecreatorprogram-experientialhiring-activity-7348653060803416066-s_Bi",
            "Send a WhatsApp Message": "https://www.linkedin.com/posts/deekshantsharma_hirex2025-thecreatorprogram-experientialhiring-activity-7348653060803416066-s_Bi",
            "Menu-driven Python project": "https://www.linkedin.com/posts/deekshantsharma_13byvimaldaga-makingindiafutureready-learntolead-activity-7348653995797663744-B-cy"
        },
        "Linux Tasks": {
            "Companies using Linux blog": "https://www.linkedin.com/pulse/why-leading-companies-use-linux-business-insights-benefits-sharma-wr4tc",
            "Linux GUI programs commands": "https://www.linkedin.com/posts/deekshantsharma_1-nautilus-gnome-files-file-manager-activity-7357799830741504004--1O0",
            "Change Linux program icons": "https://www.linkedin.com/posts/deekshantsharma_tags-linux-opensource-activity-7355077793363214336-yk3-",
            "Add terminals/GUI in Linux": "https://www.linkedin.com/posts/deekshantsharma_1-nautilus-gnome-files-file-manager-activity-7357799830741504004--1O0",
            "Ctrl+C/Ctrl+Z signals": "https://www.linkedin.com/posts/deekshantsharma_activity-7359062380141563904-ijt-"
        },
        "Docker Tasks": {
            "Docker case study blog": "https://www.linkedin.com/pulse/docker-enterprise-case-studies-across-industries-deekshant-sharma-jeyic",
            "Run tools in Docker": "https://www.linkedin.com/posts/deekshantsharma_docker-flask-python-activity-7359076986020909056-u1S-",
            "Apache in Docker": "https://www.linkedin.com/posts/deekshantsharma_docker-apache-httpd-activity-7359094926661349379-heio",
            "systemctl in Docker": "https://www.linkedin.com/posts/deekshantsharma_docker-systemd-linux-activity-7359095545728045058-n5PW",
            "GUI in Docker": "https://www.linkedin.com/posts/deekshantsharma_docker-aws-ec2-activity-7359099604371468290-S5ai",
            "Sound in Docker": "https://www.linkedin.com/posts/deekshantsharma_docker-vlc-devops-activity-7359102580930629634-FIZg",
            "Docker in Docker": "https://www.linkedin.com/posts/deekshantsharma_docker-devops-dind-activity-7359103482835996672-cief"
        },
        "Git/GitHub Tasks": {
            "Git repository setup": "https://www.linkedin.com/posts/deekshantsharma_1-set-up-and-manage-a-repository-activity-7359118497064407041-G_qO",
            "Branch and merge": "https://www.linkedin.com/posts/deekshantsharma_1-set-up-and-manage-a-repository-activity-7359118497064407041-G_qO",
            "Fork and pull request": "https://www.linkedin.com/posts/deekshantsharma_1-set-up-and-manage-a-repository-activity-7359118497064407041-G_qO"
        },
        "AWS Tasks": {
            "AWS case study blog": "https://www.linkedin.com/posts/deekshantsharma_real-world-aws-user-case-studies-how-businesses-activity-7358870639031603201-xwqk",
            "EC2 launch/terminate": "https://www.linkedin.com/posts/deekshantsharma_aws-ec2-cloudwatch-activity-7358890786077249536-K6ib",
            "CloudWatch logs": "https://www.linkedin.com/posts/deekshantsharma_aws-ec2-cloudwatch-activity-7358890786077249536-K6ib",
            "S3 storage classes": "https://www.linkedin.com/posts/deekshantsharma_real-world-aws-user-case-studies-how-businesses-activity-7358870639031603201-xwqk"
        },
        "Kubernetes Tasks": {
            "Kubernetes case study": "https://www.linkedin.com/posts/deekshantsharma_activity-7359050500488507392-w6BN",
            "Live stream website": "https://www.linkedin.com/posts/deekshantsharma_activity-7359059556787736577-awds"
        }
    }

    # Create tabs for each category
    tabs = st.tabs(list(task_categories.keys()))
    
    for tab, (category, tasks) in zip(tabs, task_categories.items()):
        with tab:
            selected_task = st.selectbox(
                f"Select {category} task",
                ["Select a task"] + list(tasks.keys()),
                key=f"select_{category}"
            )
            
            if selected_task != "Select a task":
                url = tasks[selected_task]
                st.markdown(f"**Selected Task:** {selected_task}")
                
                # Display LinkedIn post preview
                st.components.v1.html(f"""
                <div style="border:1px solid #e0e0e0; border-radius:8px; padding:10px; margin:10px 0;">
                    <h3 style="margin-top:0;">LinkedIn Post Preview</h3>
                    <p>Click below to view the full post on LinkedIn:</p>
                    <a href="{url}" target="_blank" style="display: inline-block; background-color: #0A66C2; color: white; padding: 8px 16px; text-align: center; text-decoration: none; border-radius: 24px; font-weight: 600;">
                        View on LinkedIn
                    </a>
                </div>
                """, height=200)
                
                # QR code option
                if st.checkbox("Show QR code for mobile sharing", key=f"qr_{category}"):
                    import qrcode
                    from io import BytesIO
                    
                    img = qrcode.make(url)
                    buf = BytesIO()
                    img.save(buf, format="PNG")
                    st.image(buf, caption="Scan to open on mobile", width=200)

# Add this to your main dashboard layout
linkedin_task_showcase()