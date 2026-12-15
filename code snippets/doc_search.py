import os
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
EMBED_MODEL = os.getenv("EMBED_MODEL")
KB_FOLDER = os.getenv("KB_FOLDER")
def get_embedding(text):
    response=client.embeddings.create(
        model=EMBED_MODEL,
        input=text,
    )
    return response.data[0].embedding
def cosine_similarity(A,B):
    dot_prod=numpy.dot(A,B)
    norm_A=numpy.linalg.norm(A)
    norm_B=numpy.linalg.norm(B)
    return dot_prod / (norm_A * norm_B)
 
#load docs
def load_docs(folder=KB_FOLDER):
    documents=[]

    for filename in sorted(os.listdir(folder)):
        if not filename.endswith(".txt"):
            continue
        path=os.path.join(folder,filename)
        with open(path,'r',encoding="utf-8") as f :
            documents.append(
                {
                    'source': filename,
                    'text': f.read()
                
                }
            )

    return documents  

def add_embeddings(documents):
    for document in documents:
        vector=get_embedding(document['text'])
        document['vector']=vector

    return documents

def search(query,documents,top_k=3):

    query_vector=get_embedding(query)
    results=[]
    for document in documents:
        score=cosine_similarity(query_vector,document['vector'])
        results.append(
            {
                'score':float(score),
                'source':document['source'],
                'text':document['text'],
                'size':len(document['text'])
            }
        )

    results.sort(key=lambda rec:rec['score'],reverse=True)
    return results[:top_k]

def test(user_query,dcouments,top_k=3):
    print(f'\nUser Query: {user_query}')
    results=search(user_query,dcouments,top_k)
    for r in results:
        print(f"\nScore: {r['score']:.2f}, Source: {r['source']}, Size: {r['size']} characters")




#testing................
documents=load_documents() 
documents=add_embeddings(documents)
print(f'we have embeeded {len(documents)} documents')

user_query='how many days will i get for maternity leave?'
test(user_query,documnets)
