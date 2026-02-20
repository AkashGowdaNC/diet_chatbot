import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from pymongo import MongoClient
from datetime import datetime
from fastapi import FastAPI, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
load_dotenv()
groq_api_key = os.getenv("GROQ_API_KEY")
mango_uri = os.getenv("mango_uri")
client=MongoClient(mango_uri)
db = client["chat"]
collection=db["users"]
app=FastAPI()
class chatRequest(BaseModel):
    user_id: str
    question: str
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True
)
prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "you are a diet specialist, give me a output accordingly"),
        ("placeholder","{history}"),
        ("user","{question}")
    ]
)

llm = ChatGroq(api_key=groq_api_key , model="llama-3.1-8b-instant")
chain=prompt | llm



def get_history(user_id):
    chats=collection.find({"user_id" :user_id}).sort("timestamp",1)
    history=[]
    ("user","{question}")

    for chat in chats:
        history.append( (chat["role"],chat["message"]))
    return history
@app.get("/") #root route
def home():
    return {"message":"Welcome to the chat API"}
@app.post("/chat")
def chat(request: chatRequest):
    history=get_history(request.user_id)
    response = chain.invoke({"history":history,"question": request.question})
    collection.insert_one({
        "user_id":request.user_id,
        "role":"user",
        "message":request.question,
        "timestamp":datetime.utcnow()
    })
    collection.insert_one({
        "user_id":request.user_id,
        "role":"assistant",
        "message":response.content,
        "timestamp":datetime.utcnow()
    })

    return {"response":response.content}
