# First let's do an import. If you get an Import Error, double check that your Kernel is correct..

from dotenv import load_dotenv
import os
from xai_sdk import Client
from xai_sdk.chat import user, system
# Next it's time to load the API keys into environment variables
# If this returns false, see the next cell!
load_dotenv(override=True)
openai_api_key = os.getenv('OPENAI_API_KEY')
GROK_API_KEY = os.getenv('GROK_API_KEY')




if openai_api_key:
    print(f"OpenAI API Key exists and begins {openai_api_key[:8]}")
else:
    print("OpenAI API Key not set - please head to the troubleshooting guide in the setup folder")
    
if GROK_API_KEY:
    print(f"GROK API Key exists and begins {GROK_API_KEY[:8]}")
    
client = Client(
    api_key=GROK_API_KEY,
    timeout=3600, # Override default timeout with longer timeout for reasoning models
)
    
    
def main():
    print("Hello from ai-hangman!")
    chat = client.chat.create(
        model="grok-2-latest",
        messages=[
            system("You are a helpful assistant."),
            user("What is the capital of France?"),
        ],
    )
    response = chat.sample()
    print(response.content)

if __name__ == "__main__":
    main()
