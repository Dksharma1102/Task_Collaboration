import streamlit as st
import boto3
from instance_logger import write_local_log, push_to_cloudwatch
import configparser
import config
st.set_page_config(page_title="AWS EC2 & CloudWatch Tool", layout="centered")
st.title("🔐 AWS EC2 Automation with Boto3 (No Key Required)")

# --- Step 1: AWS Credential Input ---
st.header("Step 1: Enter AWS Credentials")
access_key=config.init()['aws_access_key']
secret_key=config.init()['aws_secret_key']
region=config.init()['region']  
# access_key = st.text_input("AWS Access Key", type="password")
# secret_key = st.text_input("AWS Secret Key", type="password")
# region = st.text_input("Region", value="us-east-1")

if access_key and secret_key and region:
    try:
        ec2 = boto3.client(
            "ec2",
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region
        )
        ec2.describe_instances()
        st.success("✅ AWS credentials are valid!")

        st.header("Step 2: Choose a Task")
        task = st.selectbox("Select a task", [
            "Select",
            "Launch EC2 Instance (No Key)",
            "Terminate EC2 Instance",
            "View CloudWatch Logs"
        ])

        # --- Launch EC2 Instance ---
        if task == "Launch EC2 Instance (No Key)":
            st.subheader("🚀 Launch EC2 Instance (without key pair)")
            ami_id = st.text_input("AMI ID", value="ami-0c55b159cbfafe1f0")
            instance_type = st.selectbox("Instance Type", ["t2.micro", "t2.small"])

            if st.button("Launch Instance"):
                response = ec2.run_instances(
                    ImageId=ami_id,
                    InstanceType=instance_type,
                    MinCount=1,
                    MaxCount=1,
                    TagSpecifications=[{
                        'ResourceType': 'instance',
                        'Tags': [{'Key': 'Name', 'Value': 'StreamlitEC2'}]
                    }]
                )
                instance = response['Instances'][0]
                instance_id = instance['InstanceId']
                name = "StreamlitEC2"
                status = "running"

                # Log
                log_line = write_local_log(instance_id, name, region, status)
                push_to_cloudwatch(log_line, access_key, secret_key, region)

                st.success(f"✅ Instance launched! ID: {instance_id}")

        # --- Terminate EC2 Instance ---
        elif task == "Terminate EC2 Instance":
            st.subheader("🛑 Terminate EC2 Instance")
            instance_id = st.text_input("Instance ID")

            if st.button("Terminate"):
                ec2.terminate_instances(InstanceIds=[instance_id])
                name = "Unknown"
                status = "terminated"

                # Log
                log_line = write_local_log(instance_id, name, region, status)
                push_to_cloudwatch(log_line, access_key, secret_key, region)

                st.success(f"✅ Instance {instance_id} terminated.")

        # --- View CloudWatch Logs ---
        elif task == "View CloudWatch Logs":
            st.subheader("📄 View CloudWatch Logs")

            logs_client = boto3.client(
                "logs",
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key,
                region_name=region
            )

            try:
                log_groups = logs_client.describe_log_groups(limit=50)
                group_names = [lg['logGroupName'] for lg in log_groups['logGroups']]

                if not group_names:
                    st.warning("⚠️ No log groups found.")
                else:
                    log_group = st.selectbox("Choose Log Group", group_names)

                    streams = logs_client.describe_log_streams(
                        logGroupName=log_group,
                        orderBy='LastEventTime',
                        descending=True,
                        limit=20
                    )
                    stream_names = [s['logStreamName'] for s in streams['logStreams']]

                    if not stream_names:
                        st.warning("⚠️ No log streams in selected group.")
                    else:
                        log_stream = st.selectbox("Choose Log Stream", stream_names)

                        if st.button("Fetch Logs"):
                            events = logs_client.get_log_events(
                                logGroupName=log_group,
                                logStreamName=log_stream,
                                startFromHead=True
                            )
                            st.info("📥 Log Events:")
                            for event in events['events']:
                                st.code(event['message'])

            except Exception as e:
                st.error(f"❌ Failed to fetch logs: {e}")

    except Exception as e:
        st.error(f"❌ Invalid AWS credentials or error: {e}")
else:
    st.info("Please enter AWS credentials to proceed.")
