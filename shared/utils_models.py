from strands.models.openai import OpenAIModel
from strands.models.bedrock import BedrockModel
from strands.models.ollama import OllamaModel
from typing import Dict, Any
import boto3, os, logging, yaml, re
from dotenv import load_dotenv

logging.basicConfig(format='[%(asctime)s] p%(process)s {%(filename)s:%(lineno)d} %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)
load_dotenv()

def openai_model(model_id:str) -> OpenAIModel:
    openai_key = os.getenv("OPENAI_API_KEY")
    if not openai_key:
        raise ValueError("OPENAI_API_KEY environment variable is not set")

    model_openai = OpenAIModel(
        client_args={
            "api_key": openai_key,
        },
        # **model_config
        model_id=model_id,
        params={
            # "max_tokens": 1000,
            "temperature": 0.1,
            "top_p": 0.9
        }
    )
    return model_openai

def bedrock_model(model_id:str) -> BedrockModel:
    if not model_id:
        raise ValueError("Model ID is not provided")

    region_name = os.getenv("AWS_REGION")
    aws_access_key_id = os.getenv("AWS_ACCESS_KEY")
    aws_secret_access_key = os.getenv("AWS_SECRET_KEY")
    if not region_name or not aws_access_key_id or not aws_secret_access_key:
        raise ValueError("AWS_REGION, AWS_ACCESS_KEY, or AWS_SECRET_KEY environment variables are not set")

    session = boto3.Session(
        region_name=region_name,
        aws_access_key_id=aws_access_key_id,
        aws_secret_access_key=aws_secret_access_key
    )

    model_bedrock = BedrockModel(
        model_id=model_id,
        temperature=0.1,
        top_p=0.9,
        boto_session=session
        )
    return model_bedrock

def ollama_model(model_id:str) -> OllamaModel:
    if not model_id:
        raise ValueError("Model ID is not provided")

    host = os.getenv("OLLAMA_HOST")
    if not host:
        raise ValueError("OLLAMA_HOST environment variable is not set")

    model_ollama = OllamaModel(
        host=host,
        model_id=model_id,
        temperature=0.1,
        top_p=0.9
        )
    return model_ollama

def load_configs(config_path:str) -> Dict:
    with open(config_path, 'r') as f:
        full_config = yaml.safe_load(f)
    return full_config

def sanitize_response(response:Any) -> str:
    # Regex pattern to match anything between <...> and </...>
    pattern = r'</?[\w]+>.*?</?[\w]+>'
    clean = re.sub(pattern, '', response.message['content'][0]['text'])
    # Convert **bold** → *bold*
    clean = re.sub(r"\*\*(.*?)\*\*", r"*\1*", clean)
    # Remove markdown links [text](url) → text: url
    clean = re.sub(r"\[(.*?)\]\((.*?)\)", r"\1: \2", clean)
    # Strip unsupported list bullets ("- " or numbered lists)
    clean = re.sub(r"^\s*[-*]\s*", "- ", clean, flags=re.MULTILINE)
    return clean