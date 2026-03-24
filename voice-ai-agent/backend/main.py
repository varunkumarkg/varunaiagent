from fastapi import FastAPI, WebSocket
from services.stt import create_live_transcription
import asyncio

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Voice AI Agent Running"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("Client connected")

    async def send_text(text):
        await websocket.send_text(text)

    def callback(text):
        asyncio.create_task(send_text(text))

    dg_connection = create_live_transcription(callback)

    if dg_connection is None:
        print("Deepgram failed")
        return

    try:
        while True:
            audio_chunk = await websocket.receive_bytes()

            if audio_chunk and len(audio_chunk) > 0:
                try:
                    dg_connection.send(audio_chunk)
                except Exception as e:
                    print("Send error:", e)

    except Exception as e:
        print("Connection closed:", e)
        try:
            dg_connection.close()
        except:
            pass