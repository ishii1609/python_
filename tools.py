from datetime import datetime
import requests
import json
from utilities.utilities import log
from rag import search
def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    #TOOLS=[{},{},{}...]
def get_city_weather(city):
   url=f'https://wttr.in/{city}?format=3'
   response = requests.get(url,timeout=10)
   response.raise_for_status() #http error agr kuch galalt hua
   return response.text
   
def mycity():
    return "My city is delhi "

def search_knowledge_base(query):
    results=search(query,top_k=2)
    log(f'knowlege base search{query}')
    for r in results:
        log(f'{r['score']:.2f} {r['source']} #{r['chunk_id']} ')
    
    blocks=[]
    for r in results:
        sourceFilename=r['source']
        chunkId=r['chunk_id']   
        chunkText=r['text']

        header=f" {sourceFilename},  #{chunkId}"
        block=f'{header}\n{chunkText}'
        blocks.append(block)

    return '\n\n'.join(blocks)    
TOOLS=[
    {
        "type":"function",
        "function":{
            "name":"get_current_time",
            "description":"Get the current date and time in the format YYYY-MM-DD HH:MM:SS",
            "parameters":{
                "type":"object",
                "properties":{
                   
                }
            }
        }

    },

    {
        "type":"function",
        "function":{
            "name":"get_city_weather",
            "description":"Get the current weather for a given city",
            "parameters":{
                "type":"object",
                "properties":{
                    "city":{
                        "type":"string",
                        "description":"The name of the city"
                        
                    }
                },
               "required":["city"]
            }
        }

    },
    
    {
        "type":"function",
        "function":{
            "name":"mycity",
            "description":"Get the name of my city",
            "parameters":{
                "type":"object",
                "properties":{
                   
                }
            }
        }

    },

    {
        "type":"function",
        "function":{
            "name":"search_knowledge_base",
            "description":"Search the knowledge base for relevant information based on a query. us ethis for queries based on the company ",
            "parameters":{
                "type":"object",
                "properties":{
                    "query":{
                        "type":"string",
                        "description":"The query to search in the knowledge base"
                        
                    }
                },
               "required":["query"]
            }
        }
    }


]


#MAP BNAYA SO THAT ACTUAL FN Ka access kr sku throuh name
FUNCTION_NAME_TO_FUNCTION_MAP = {
    "get_current_time": get_current_time,
    "get_city_weather": get_city_weather,
    "mycity": mycity,
    "search_knowledge_base": search_knowledge_base
}

def run_tool(tool_call):
    func_name=tool_call.function.name
    func_args={}
    try:
        func_args=json.loads(tool_call.function.arguments)
        log(f"{func_name} called with arguments {func_args}") 
        fn=FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
        result=fn(**func_args)
    except Exception as e:
        result=f"Error while calling tool {func_name} with arguments {func_args}: {str(e)}"  
    log(f"      {result}")
    return str(result)
