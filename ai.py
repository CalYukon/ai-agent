import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if api_key is None:
    raise RuntimeError("api key not found")

client = genai.Client(api_key=api_key)

prompt = input("your prompt here:")

response = client.models.generate_content(
    model='gemini-2.5-flash', contents=prompt
)
if response.usage_metadata is None:
    raise RuntimeError("Metadata unavailable")
prompt_token_count=response.usage_metadata.prompt_token_count
candidates_token_count=response.usage_metadata.candidates_token_count
print(f"User prompt: {prompt}")
print(f"Prompt tokens: {prompt_token_count}\nResponse tokens: {candidates_token_count}")
print("Response:\n" + response.text)
