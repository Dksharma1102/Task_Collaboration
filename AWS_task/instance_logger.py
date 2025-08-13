# instance_logger.py
import boto3
import datetime

LOG_GROUP = "/ec2/instance-log"
LOG_STREAM = "instance-events"

def write_local_log(instance_id, name, region, status):
    timestamp = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    log_line = f"{timestamp} | Name: {name} | ID: {instance_id} | Region: {region} | Status: {status}\n"
    with open("instance_log.txt", "a") as f:
        f.write(log_line)
    return log_line

def push_to_cloudwatch(log_line, access_key, secret_key, region):
    client = boto3.client(
        'logs',
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        region_name=region
    )

    # Ensure log group exists
    try:
        client.create_log_group(logGroupName=LOG_GROUP)
    except client.exceptions.ResourceAlreadyExistsException:
        pass

    # Ensure log stream exists
    try:
        client.create_log_stream(logGroupName=LOG_GROUP, logStreamName=LOG_STREAM)
    except client.exceptions.ResourceAlreadyExistsException:
        pass

    # Get next token
    try:
        response = client.describe_log_streams(logGroupName=LOG_GROUP, logStreamNamePrefix=LOG_STREAM)
        token = response['logStreams'][0].get('uploadSequenceToken')
    except:
        token = None

    kwargs = {
        'logGroupName': LOG_GROUP,
        'logStreamName': LOG_STREAM,
        'logEvents': [{
            'timestamp': int(datetime.datetime.utcnow().timestamp() * 1000),
            'message': log_line
        }]
    }

    if token:
        kwargs['sequenceToken'] = token

    client.put_log_events(**kwargs)
