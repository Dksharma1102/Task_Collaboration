# config.py
import configparser
import os

def init():
    config = configparser.ConfigParser()
    config_file = os.path.join(os.path.dirname(__file__), 'config.ini')
    
    if not os.path.exists(config_file):
        raise FileNotFoundError(f"config.ini not found at {config_file}")
    
    config.read(config_file)

    try:
        return {
            'aws_access_key': config['AWS']['AWS_ACCESS_KEY_ID'],
            'aws_secret_key': config['AWS']['AWS_SECRET_ACCESS_KEY'],
            'region': config['AWS']['AWS_REGION']
        }
    except KeyError as e:
        raise KeyError(f"Missing required configuration in config.ini: {e}")