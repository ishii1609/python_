import os
from openai import OpenAI
from dotenv import load_dotenv


load_dotenv()
client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
stream=client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[{"role": "user", "content": "whats ai in 50 words"}],
    stream=True
)
full_response=""
for chunk in stream:
    
    piece=(chunk.choices[0].delta)
    if piece:
        print(piece.content,end="",flush=True)
        full_response+=piece.content