from strands.models.openai import OpenAIModel
from strands.models.bedrock import BedrockModel
from strands.models.ollama import OllamaModel
import boto3, os
from dotenv import load_dotenv

load_dotenv()

def openai_model():
    model_openai = OpenAIModel(
        client_args={
            "api_key": os.getenv("OPENAI_API_KEY"),
        },
        # **model_config
        model_id="gpt-4o-mini",
        params={
            "max_tokens": 1000,
            "temperature": 0.7,
        }
    )
    return model_openai

def bedrock_model():
    session = boto3.Session(
        region_name=os.getenv("AWS_REGION"),
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY"),
        aws_secret_access_key=os.getenv("AWS_SECRET_KEY")
    )

    model_bedrock = BedrockModel(
        model_id="amazon.nova-pro-v1:0",
        temperature=0.1,
        top_p=0.9,
        boto_session=session
        )
    return model_bedrock

def ollama_model():
    model_ollama = OllamaModel(
        host="http://localhost:11434",
        model_id="llama3.2:latest"
        )
    return model_ollama