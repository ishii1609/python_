from openai import OpenAI
from dotenv import load_dotenv
import json
from tools import TOOLS,run_tool #module ko .py extension k stth ni likhte
from utilities.utilities import log
import os
from types import SimpleNamespace
load_dotenv() #looks for .env file by default and loads env variables
client = OpenAI(
    base_url=os.getenv("BASE_URL") ,#taaki local m jo ollama  chl rh h vhn hit ho vran by default oprn ai ka use hojaega
    api_key=os.getenv("API_KEY")#cuz ollma doesnt need api key
)
messages=[]
MAX_STEPS=5
messages.append({"role": "system", "content": "You are a helpful, humble assistant for Zorvex Technologies employees. "
        "Answer general questions (programming, science, advice) from your own knowledge. "
        "Use get_current_time, get_city_weather and get_user_city only for the current time, the weather, or the user's city. "
        "For ANY question about Zorvex policies, benefits, leave, medical cover, HR, hiring, tech processes, incident reports or travel expenses, "
        "you MUST first call search_knowledge_base. "
        "Answer company questions ONLY from the text that search_knowledge_base returns. Do not use outside knowledge for company facts. "
        "After the answer, cite the source like (leave_policy.txt #3). "
        "If the returned text does not contain the answer, say exactly: I could not find this in the knowledge base. "
        "Keep answers under 100 words."})

def stream_chat(history):
   stream=client.chat.completions.create(
      model=os.getenv("MODEL"),
      messages=history,
      tools=TOOLS,
      stream=True
   )
   full_response=""
   calls={}
   label_printed=False

   for chunk in stream:
      
      if not chunk.choices:
         continue
      piece=(chunk.choices[0].delta)
      if piece.content:
         if not label_printed:
            print("ASSISTANT.. ",end="",flush=True)
            label_printed=True
         print(piece.content,end="",flush=True)
         full_response+=piece.content
      
      for tc in (piece.tool_calls or []):
         obj=calls.setdefault(
            tc.index,

         SimpleNamespace(id=None,function=SimpleNamespace(name="",arguments="")),
         )
         if tc.id:
            obj.id=tc.id
         if tc.function and tc.function.name:
            obj.function.name+=tc.function.name
         if tc.function and tc.function.arguments:
            obj.function.arguments+=tc.function.arguments   

   if label_printed:
      print()
   calls_list=[]
   for key in  sorted(calls):
      calls_list.append(calls[key])
   return full_response,calls_list  
  
def build_tool_calls_payload(tool_calls):
   payload=[]
   for tool_call in tool_calls:
      tool_call_dict={
         "id":tool_call.id,
         "type":"function",
         "function":{
            "name":tool_call.function.name,
            "arguments":tool_call.function.arguments
         },
      }  
      payload.append(tool_call_dict)
   return payload 
   




while(True):
    user_input=input("\n User: ")
    messages.append({"role": "user", "content": user_input})

  #tool-call-chaining
    for step in range(MAX_STEPS):
       full_response,tool_calls=stream_chat (messages)
     

   
       
       if not tool_calls:
          break 
       log(f"step{step+1}:model requested{len(tool_calls)} tool calls")   
       messages.append({
        "role":"assistant",
        "content":full_response,
        "tool_calls":build_tool_calls_payload(tool_calls)
         })
       
       for tool_call in tool_calls:
          result=run_tool(tool_call)
          messages.append({
            "role":"tool",
            "tool_id":tool_call.id,
            "content":str(result)
          })
    
    else:
       fallback="sorry couldnt complete within step limit"  
       messages.append({
        "role":"assistant",
        "content":fallback
      })
       print("\n Assistant: "+ fallback)
       continue    

    messages.append({
    "role":"assistant",
    "content":full_response
    })

    
    