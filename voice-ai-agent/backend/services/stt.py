import websocket
import json
import threading
import time

DEEPGRAM_API_KEY = "9b592e1a98b70051ba24d4027b0bb7a13f82a310"


def create_live_transcription(callback):
    try:
        url = "wss://api.deepgram.com/v1/listen?encoding=linear16&sample_rate=16000&language=en-IN"

        headers = [
            f"Authorization: Token {DEEPGRAM_API_KEY}"
        ]

        ws = websocket.WebSocketApp(
            url,
            header=headers,
            on_open=lambda ws: print("Deepgram Connected"),
            on_message=lambda ws, message: on_message(message, callback),
            on_error=lambda ws, error: print("DG Error:", error),
            on_close=lambda ws, code, msg: print("DG Closed")
        )

        thread = threading.Thread(target=ws.run_forever)
        thread.daemon = True
        thread.start()

        # ✅ Keep alive
        threading.Thread(target=keep_alive, args=(ws,), daemon=True).start()

        return ws

    except Exception as e:
        print("Deepgram init error:", e)
        return None


def on_message(message, callback):
    try:
        data = json.loads(message)

        transcript = data.get("channel", {}).get("alternatives", [{}])[0].get("transcript", "")

        if transcript:
            print("Transcript:", transcript)
            callback(transcript)

    except Exception as e:
        print("Processing error:", e)


def keep_alive(ws):
    while True:
        try:
            ws.send(b'\x00')
            time.sleep(2)
        except:
            break