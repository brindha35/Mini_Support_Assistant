
import json
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_ollama import ChatOllama

from embeddings import create_vector_store
from rag import ask_question
from prompts import CLASSIFICATION_PROMPT
from openai import OpenAI
from tools import get_customer, get_order_status
from typing import Any

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_vector_store()
    yield

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)



app = FastAPI(
    title="RAG Support Assistant",
    lifespan=lifespan
)


class AskRequest(BaseModel):
    question: str


class ClassifyRequest(BaseModel):
    message: str


@app.get("/")
def home():
    return {"message": "RAG Support Assistant is running"}


@app.post("/ask")
def ask(request: AskRequest):
    result = ask_question(request.question)
    return result


@app.post("/classify")
def classify(request: ClassifyRequest):
    llm = ChatOllama(
        model="llama3.2:3b",
        temperature=0,
        format="json"
    )

    prompt = CLASSIFICATION_PROMPT.replace(
        "{message}",
        request.message
    )

    response = llm.invoke(prompt)

    try:
        result = json.loads(response.content)
        return result
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=500,
            detail="Classification output is not valid JSON"
        )

    
class ChatRequest(BaseModel):
    message: str


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_customer",
            "description": "Get customer details using customer ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {"type": "integer"}
                },
                "required": ["customer_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Get order status using order ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "integer"}
                },
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_product_manual",
            "description": "Search the product manual and answer questions about the coffee maker. Use this for product instructions, cleaning, setup, troubleshooting, warranty and product-related questions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {"type": "string"}
                },
                "required": ["question"]
            }
        }
    }
]



@app.post("/chat")
def chat(request: ChatRequest):

    response = client.chat.completions.create(
        model="llama3.2:3b",
        messages=[
            {
                "role": "user",
                "content": request.message
            }
        ],
        tools=TOOLS,
        tool_choice="auto"
    )

    message = response.choices[0].message

    if message.tool_calls:

        results = []

        for tool_call in message.tool_calls:

            tool_name = tool_call.function.name
            arguments = json.loads(
                tool_call.function.arguments
            )

            if tool_name == "get_customer":
                result = get_customer(**arguments)

            elif tool_name == "get_order_status":
                result = get_order_status(**arguments)

            elif tool_name == "search_product_manual":
                result = ask_question(**arguments)

            else:
                result = {"error": "Unknown tool"}

            results.append({
                "tool": tool_name,
                "result": result
            })

        return {"results": results}

    return {"answer": message.content}