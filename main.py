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




""" if openai_api_key:
    print(f"OpenAI API Key exists and begins {openai_api_key[:8]}")
else:
    print("OpenAI API Key not set - please head to the troubleshooting guide in the setup folder")
    
if GROK_API_KEY:
    print(f"GROK API Key exists and begins {GROK_API_KEY[:8]}")
     """
""" grok_python_client = Client(
    api_key=GROK_API_KEY,
    timeout=3600, # Override default timeout with longer timeout for reasoning models
) """

client = Client(api_key=os.getenv('GROK_API_KEY'))
response = client.image.sample(
    model="grok-imagine-image",
    prompt="A title of a game called 'HANGMAN' in ASCII art",
    image_format="url"
)
print(response.url)

""" 
# response = chat.sample()
print(response.content) 

messages = [
    system("You are creating a hangman game. Select a random lower case word from the dictionary."),
    user("Please select a word to start the game. When you have selected a word, return the length of the word")
]

response = chat.sample()
print(response.content) 
underscore_count = response.content.count('_')

while underscore_count > 0:
    user_input = input("Enter a letter:")
    messages = [
    system("We are playing a hangman game. The word to guess is: " + response.content),
    user("The user has guessed the letter: " + user_input + ". Please respond with the word with the guessed letter replaced by an underscore. If the letter is not in the word, say so. If the user has geuessed all the letters, them them they have won  and ask the user if they want to play again. If they say no, say goodbye and end the game.If the user has guessed a letter that is in the word, say so and ask the user to guess a letter again.")
    ]
    chat = grok_python_client.chat.create(
    model="grok-4-1-fast-reasoning",
    messages=messages,)
    response = chat.sample()
    print(response.content) 
    underscore_count = underscore_count - 1
    user_input = '' # Reset the user input

 """