import sys
import json
import logging
import asyncio
import websockets
import keyboard

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Action mapping
ACTION_KEY_MAP = {
    "play_pause": "play/pause media",
    "next": "next track",
    "previous": "previous track",
    "volume_up": "volume up",
    "volume_down": "volume down"
}

# The public URL of your Central Relay server (e.g. ws://localhost:8000 or wss://app.up.railway.app)
CENTRAL_SERVER_URL = "ws://localhost:8000/ws/laptop"

async def connect_to_relay():
    logger.info(f"Connecting to Central Server at {CENTRAL_SERVER_URL}...")
    try:
        async with websockets.connect(CENTRAL_SERVER_URL) as websocket:
            # Wait for the initial room_code message
            msg = await websocket.recv()
            data = json.loads(msg)
            
            if data.get("type") == "room_code":
                room_code = data.get("code")
                print("="*50)
                print(f"✅ CONNECTED!")
                print(f"Go to the web interface and enter ROOM CODE: {room_code}")
                print("="*50)
            
            # Now listen for forwarded commands
            while True:
                msg = await websocket.recv()
                try:
                    command = json.loads(msg)
                    action = command.get("action")
                    if action in ACTION_KEY_MAP:
                        key = ACTION_KEY_MAP[action]
                        keyboard.send(key)
                        logger.info(f"Executing macro: {key}")
                    else:
                        logger.warning(f"Unknown action received: {action}")
                except json.JSONDecodeError:
                    logger.error(f"Failed to parse command from relay: {msg}")

    except Exception as e:
        logger.error(f"Disconnected or failed: {e}")
        logger.info("Reconnecting in 5 seconds...")
        await asyncio.sleep(5)
        await connect_to_relay()

if __name__ == "__main__":
    try:
        if len(sys.argv) > 1:
            CENTRAL_SERVER_URL = sys.argv[1]
        asyncio.run(connect_to_relay())
    except KeyboardInterrupt:
        print("\nAgent stopped.")
