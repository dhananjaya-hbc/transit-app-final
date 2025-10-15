from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import os

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Load environment variables
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

class Message(BaseModel):
    content: str
    sender: str

class Timetable(BaseModel):
    route: str
    schedule: List[str]

@app.get("/")
def read_root():
    return {"message": "Welcome to the Smart Transit Companion API"}

@app.post("/chat/")
def chat(message: Message):
    # Here you would integrate your AI logic to process the message
    response = f"Received message from {message.sender}: {message.content}"
    return {"response": response}

@app.get("/timetables/", response_model=List[Timetable])
def get_timetables():
    # This is a placeholder for actual timetable data retrieval
    return [
        {"route": "Colombo to Kandy", "schedule": ["08:00 AM", "09:00 AM", "10:00 AM"]},
        {"route": "Colombo to Galle", "schedule": ["08:30 AM", "09:30 AM", "10:30 AM"]}
    ]

@app.get("/api-key/")
def get_api_key():
    if GOOGLE_API_KEY:
        return {"google_api_key": GOOGLE_API_KEY}
    raise HTTPException(status_code=404, detail="API key not found")