from openai import OpenAI
import os
import numpy
from dotenv import load_dotenv
load_dotenv()
client=OpenAI(
base_url=os.getenv("BASE_URL"),
api_key=os.getenv("API_KEY")
)
def get_embedding(text):
    response=client.embeddings.create(
        model=os.getenv("EMBED_MODEL"),
        input=text,
    )
    return response.data[0].embedding

def cosine_similarity(A,B):
    dot_prod=numpy.dot(A,B)
    norm_A=numpy.linalg.norm(A)
    norm_B=numpy.linalg.norm(B)
    return dot_prod / (norm_A * norm_B)

text1='python is a programming language'
text2='python is used for data science'
text3='i love eating chocolate'

get_embedding1=get_embedding(text1)
get_embedding2=get_embedding(text2)
get_embedding3=get_embedding(text3)

similarity1=cosine_similarity(get_embedding1,get_embedding2)
similarity2=cosine_similarity(get_embedding1,get_embedding3)

print(f"Cosine similarity between text1 and text2: {similarity1}")
print(f"Cosine similarity between text1 and text3: {similarity2}")