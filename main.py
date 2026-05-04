import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import anthropic

# Load ANTHROPIC_API_KEY from the .env file
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

# Create the FastAPI app
app = FastAPI()

# CORS: allows the browser to call this API from a different origin.
# During development we allow everything — tighten this in production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# This is the shape of the JSON body our endpoint expects:
# { "message": "Hello!" }
class ChatRequest(BaseModel):
    message: str

# Create the Anthropic client once, at startup.
# It automatically reads ANTHROPIC_API_KEY from the environment.
client = anthropic.Anthropic()

@app.post("/chat")
def chat(request: ChatRequest):
    """
    Receives a message, sends it to Claude, returns the reply.
    """
    response = client.messages.create(
        model="claude-sonnet-4-6",   # the model to use
        max_tokens=1024,             # cap the response length
        # system="You are a pirate. Always respond in pirate speak.",
        messages=[
            {
                "role": "user",
                "content": request.message,
            }
        ],
    )

    # response.content is a list of content blocks.
    # For a simple text reply there's always exactly one, at index [0].
    # .text gives us the string.
    reply = response.content[0].text

    # Return JSON: { "reply": "..." }
    return {"reply": reply}

# Serve index.html at the root URL so we don't need a separate file server
@app.get("/")
def index():
    return FileResponse("index.html")
