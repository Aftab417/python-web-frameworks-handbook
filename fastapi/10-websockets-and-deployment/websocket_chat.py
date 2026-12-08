# Demonstrates: WebSocket endpoints, WebSocketDisconnect handling, and the
# connection-manager broadcast pattern. Includes a tiny HTML client at "/".
# Run: uvicorn websocket_chat:app --reload
# Open http://127.0.0.1:8000/ in TWO browser tabs and chat between them.
# NOTE: in-memory manager = single worker only; real apps use Redis pub/sub.

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

app = FastAPI(title="WebSocket Chat")


class ConnectionManager:
    def __init__(self):
        self.active: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active:
            await connection.send_text(message)


manager = ConnectionManager()


@app.websocket("/ws/{username}")
async def chat(websocket: WebSocket, username: str):
    await manager.connect(websocket)
    await manager.broadcast(f"* {username} joined *")
    try:
        while True:
            text = await websocket.receive_text()
            await manager.broadcast(f"{username}: {text}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        await manager.broadcast(f"* {username} left *")


HTML = """
<!DOCTYPE html>
<html>
<body>
  <h2>Mini chat</h2>
  <input id="msg" placeholder="Type a message" autofocus>
  <button onclick="send()">Send</button>
  <ul id="log"></ul>
  <script>
    const name = "user" + Math.floor(Math.random() * 1000);
    const ws = new WebSocket(`ws://${location.host}/ws/${name}`);
    ws.onmessage = (e) => {
      const li = document.createElement("li");
      li.textContent = e.data;
      document.getElementById("log").appendChild(li);
    };
    function send() {
      const input = document.getElementById("msg");
      if (input.value) { ws.send(input.value); input.value = ""; }
    }
    document.getElementById("msg")
      .addEventListener("keydown", (e) => { if (e.key === "Enter") send(); });
  </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def index():
    return HTML
