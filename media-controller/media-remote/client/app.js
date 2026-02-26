document.addEventListener("DOMContentLoaded", () => {
    const ipInput = document.getElementById("ip-input");
    const connectBtn = document.getElementById("connect-btn");
    const statusDot = document.getElementById("status-dot");
    const statusText = document.getElementById("status-text");

    // Control buttons
    const playPauseBtn = document.getElementById("play-pause-btn");
    const nextBtn = document.getElementById("next-btn");
    const prevBtn = document.getElementById("prev-btn");
    const volUpBtn = document.getElementById("vol-up-btn");
    const volDownBtn = document.getElementById("vol-down-btn");

    const controlButtons = [playPauseBtn, nextBtn, prevBtn, volUpBtn, volDownBtn];

    let ws = null;
    let autoReconnectInterval = null;
    let roomCode = localStorage.getItem("laptopRoomCode") || "";

    // Load saved Room Code
    if (roomCode) {
        ipInput.value = roomCode;
    }

    function updateStatus(connected) {
        if (connected) {
            statusDot.className = "dot connected";
            statusText.textContent = "Connected";
            connectBtn.textContent = "Disconnect";
            connectBtn.style.backgroundColor = "var(--error-color)";
            controlButtons.forEach(btn => btn.disabled = false);
        } else {
            statusDot.className = "dot disconnected";
            statusText.textContent = "Disconnected";
            connectBtn.textContent = "Connect";
            connectBtn.style.backgroundColor = "var(--primary-color)";
            controlButtons.forEach(btn => btn.disabled = true);
        }
    }

    function connectWebSocket(isReconnect = false) {
        const code = ipInput.value.trim();
        if (!code || code.length !== 6) {
            if (!isReconnect) alert("Please enter a valid 6-digit Room Code.");
            return;
        }

        if (!isReconnect) {
            // Save for future use
            localStorage.setItem("laptopRoomCode", code);
            roomCode = code;
        }

        // Clean up previous connection if exists
        if (ws) {
            ws.close();
        }

        const protocol = window.location.protocol === "https:" ? "wss://" : "ws://";
        const host = window.location.host;
        const wsUrl = `${protocol}${host}/ws/phone/${code}`;
        statusText.textContent = isReconnect ? "Reconnecting..." : "Connecting...";

        try {
            ws = new WebSocket(wsUrl);

            ws.onopen = () => {
                console.log("WebSocket connected.");
                updateStatus(true);
                // Clear any auto-reconnect intervals once successfully connected
                if (autoReconnectInterval) {
                    clearInterval(autoReconnectInterval);
                    autoReconnectInterval = null;
                }
            };

            ws.onmessage = (event) => {
                console.log("Message from server:", event.data);
            };

            ws.onclose = () => {
                console.log("WebSocket disconnected.");
                updateStatus(false);
                ws = null;

                // If we didn't manually disconnect, try auto-reconnecting
                if (connectBtn.textContent === "Disconnect" || (isReconnect && connectBtn.textContent !== "Connect")) {
                    startAutoReconnect();
                }
            };

            ws.onerror = (error) => {
                console.error("WebSocket error:", error);
                // The onclose event will fire after this
            };

        } catch (error) {
            console.error("Failed to create WebSocket:", error);
            statusText.textContent = "Connection failed";
        }
    }

    function disconnectWebSocket() {
        if (ws) {
            // Change button text immediately to prevent auto-reconnect trigger in onclose
            connectBtn.textContent = "Connect";
            ws.close();
            ws = null;
        }
        if (autoReconnectInterval) {
            clearInterval(autoReconnectInterval);
            autoReconnectInterval = null;
        }
        updateStatus(false);
    }

    function startAutoReconnect() {
        if (autoReconnectInterval) return;

        console.log("Starting auto-reconnect...");
        statusText.textContent = "Reconnecting...";

        autoReconnectInterval = setInterval(() => {
            if (!ws || ws.readyState === WebSocket.CLOSED) {
                console.log("Attempting to reconnect...");
                connectWebSocket(true);
            }
        }, 5000); // Try every 5 seconds
    }

    function sendCommand(action) {
        if (ws && ws.readyState === WebSocket.OPEN) {
            const message = JSON.stringify({ action: action });
            ws.send(message);

            // Provide haptic feedback if available on mobile
            if (navigator.vibrate) {
                navigator.vibrate(50);
            }
        }
    }

    // Event Listeners
    connectBtn.addEventListener("click", () => {
        if ((ws && ws.readyState === WebSocket.OPEN) || connectBtn.textContent === "Disconnect") {
            disconnectWebSocket();
        } else {
            connectWebSocket();
        }
    });

    // Control listeners
    playPauseBtn.addEventListener("click", () => sendCommand("play_pause"));
    nextBtn.addEventListener("click", () => sendCommand("next"));
    prevBtn.addEventListener("click", () => sendCommand("previous"));
    volUpBtn.addEventListener("click", () => sendCommand("volume_up"));
    volDownBtn.addEventListener("click", () => sendCommand("volume_down"));
});
