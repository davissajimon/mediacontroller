import os
import json
import random
import string
import logging
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Manage active laptop connections
# Dictionary mapping room_code -> WebSocket
rooms = {}

def generate_room_code(length=6):
    """Generates a random alphanumeric room code."""
    while True:
        code = ''.join(random.choices(string.digits, k=length))
        if code not in rooms:
            return code

@app.websocket("/ws/laptop")
async def laptop_websocket(websocket: WebSocket):
    await websocket.accept()
    room_code = generate_room_code()
    rooms[room_code] = websocket
    
    logger.info(f"Laptop connected and assigned Room Code: {room_code}")
    
    # Send the code back to the laptop agent
    await websocket.send_text(json.dumps({"type": "room_code", "code": room_code}))
    
    try:
        while True:
            # Keep connection alive, wait for disconnect
            await websocket.receive_text()
    except WebSocketDisconnect:
        logger.info(f"Laptop disconnected, closing Room: {room_code}")
        if room_code in rooms:
            del rooms[room_code]
    except Exception as e:
        logger.error(f"Laptop WebSocket error: {e}")
        if room_code in rooms:
            del rooms[room_code]

@app.websocket("/ws/phone/{room_code}")
async def phone_websocket(websocket: WebSocket, room_code: str):
    await websocket.accept()
    
    if room_code not in rooms:
        logger.warning(f"Phone tried to connect to invalid Room: {room_code}")
        await websocket.send_text(json.dumps({"error": "Invalid Room Code"}))
        await websocket.close()
        return
        
    logger.info(f"Phone connected to Room: {room_code}")
    laptop_ws = rooms[room_code]
    
    try:
        while True:
            # Receive command from phone
            data = await websocket.receive_text()
            try:
                # Forward to the laptop natively
                if room_code in rooms:
                    await rooms[room_code].send_text(data)
                    logger.info(f"Forwarded {data} to Laptop in Room {room_code}")
                else:
                    await websocket.send_text(json.dumps({"error": "Laptop disconnected"}))
                    break
            except Exception as e:
                logger.error(f"Error forwarding: {e}")
                
    except WebSocketDisconnect:
        logger.info(f"Phone disconnected from Room: {room_code}")
    except Exception as e:
        logger.error(f"Phone WebSocket error: {e}")


# Serve the client frontend natively
client_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "client")
app.mount("/", StaticFiles(directory=client_dir, html=True), name="client")

if __name__ == "__main__":
    import uvicorn
    # Run the server on 0.0.0.0 to be accessible over the internet
    uvicorn.run(app, host="0.0.0.0", port=8000)
