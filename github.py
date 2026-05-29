import os
from azure.ai.inference import ChatCompletionsClient
from azure.ai.inference.models import SystemMessage, UserMessage
from azure.core.credentials import AzureKeyCredential
import dotenv
dotenv.load_dotenv()
token=os.environ["GITHUB_TOKEN"]

def chatgpt(prompt):
    endpoint = "https://models.github.ai/inference"
    model = "openai/gpt-4.1-mini"

    client = ChatCompletionsClient(
        endpoint=endpoint,
        credential=AzureKeyCredential(token),
    )

    response = client.complete(
        messages=prompt,
        temperature=1.0,
        top_p=1.0,
        model=model
    )

    return response.choices[0].message.content

