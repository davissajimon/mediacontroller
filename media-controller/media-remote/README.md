# Media Remote (Cloud Relay Architecture)

A full-stack project that allows a mobile phone to control media playback on a laptop from **anywhere in the world**.

## Architecture (Central Relay)
Because free tunneling services can be unreliable to host locally, this app is designed to be hosted on a central cloud provider (like **Railway**, **Koyeb**, or **Heroku**). 

- **Cloud Server**: A Python FastAPI server deployed online. It hosts the mobile web app and acts as a central WebSocket relay.
- **Laptop Agent**: A lightweight local Python script you run on your computer that connects to the Cloud Server to receive a **6-Digit Room Code**.
- **Mobile Client**: The front-end web app served by the Cloud Server where you enter the Room Code.

---

## 1. Hosting the Cloud Server (Railway)

1. Fork or push this repository to your own GitHub account.
2. Go to [Railway](https://railway.app/) and create a new project from your GitHub repository.
3. Railway will automatically detect the `requirements.txt` in the root folder and deploy the FastAPI server.
4. Once deployed, note down the public URL Railway gives you (e.g., `https://media-remote-production.up.railway.app`).

---

## 2. Running the Laptop Agent

To actually control your laptop's media, you need to run the Agent locally.

1. Open your terminal/command prompt.
2. Navigate to the `agent` directory of this project:
   ```bash
   cd media-remote/agent
   ```
3. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the agent, passing in your deployed Railway WebSocket URL (start the URL with `wss://`):
   ```bash
   python agent.py wss://your-actual-railway-url.up.railway.app/ws/laptop
   ```
   *(If you are just testing locally, you can run `python main.py` in the `server` folder,, and then run `python agent.py` without arguments to use `ws://localhost:8000/ws/laptop`)*

5. The terminal will print a success message and give you a **6-Digit Room Code**:
   ```
   ==================================================
   ✅ CONNECTED!
   Go to the web interface and enter ROOM CODE: 123456
   ==================================================
   ```

---

## 3. Controlling from your Phone

1. On your phone (or any device, anywhere), navigate to your Railway deployment URL (e.g., `https://media-remote.up.railway.app`).
2. The UI will load. Enter the **6-digit Room Code** you received in your laptop's terminal.
3. Tap **Connect**.
4. You're ready to control your laptop's media from across the world!

## Features included
- Worldwide access with zero port-forwarding on your home network.
- Secure 6-digit Room Code pairing.
- Responsive dark-themed mobile UI.
- Touch-friendly large buttons.
- Real-time WebSocket communication.
