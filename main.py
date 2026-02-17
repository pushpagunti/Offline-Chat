from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import json
import re
from pydantic import BaseModel

from chat_engine import chat_engine
from reminder_engine import reminder_system

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

class ChatRequest(BaseModel):
    message: str

@app.get("/")
async def read_root():
    from fastapi.responses import FileResponse
    return FileResponse('static/index.html')

@app.post("/chat")
def chat_endpoint(request: ChatRequest):
    user_message = request.message
    
    try:
        # Generate raw response
        raw_response = chat_engine.generate_response(user_message)
        
        # Check for JSON intent (Simple heuristic)
        json_match = re.search(r'(\{.*\})', raw_response, re.DOTALL)
        
        response_text = raw_response
        reminders_updated = False
        
        if json_match:
            try:
                data = json.loads(json_match.group(1))
                if data.get("action") == "set_reminder":
                    task = data.get("task", "Untitled Task")
                    time_iso = data.get("time_iso")
                    
                    # Validate time_iso or just try to use it
                    # Basic validation could go here
                    
                    reminder_system.add_reminder(task, time_iso)
                    response_text = f"✅ I've set a reminder for **{task}** at **{time_iso}**."
                    reminders_updated = True
            except json.JSONDecodeError:
                pass # Failed to parse JSON, treat as text
        
        return {
            "response": response_text,
            "reminders_updated": reminders_updated
        }
        
    except Exception as e:
        print(f"Error processing chat: {e}")
        return {"response": f"Error: {str(e)}", "reminders_updated": False}

@app.get("/reminders")
async def get_reminders_endpoint():
    # Also checks for due reminders
    due = reminder_system.get_due_reminders()
    if due:
        print(f"Due reminders: {due}")
    # In a real app, we might push these via websocket. 
    # Here, the user sees them in the sidebar or we could inject them into chat if we had a persistent session.
    
    return reminder_system.get_all_reminders()

if __name__ == "__main__":
    # Pre-load model (optional, better to do on request for faster startup of UI)
    # chat_engine.load_model()
    uvicorn.run(app, host="127.0.0.1", port=8000)
