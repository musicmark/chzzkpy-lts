import collections
import io
import threading
import asyncio

# pip install pydub
# pip install edge-tts
# need ffmpeg, pyAudio or simpleaudio.
import pydub
import pydub.playback
import edge_tts

from chzzkpy_lts import ChatClient, ChatMessage

import logging

root = logging.getLogger()
root.setLevel(logging.DEBUG)
if not root.handlers:
    logging.StreamHandler().setLevel(logging.DEBUG)

# Configuration
channel_id = "service_channel_id"
authorization_key = "authorization_key"
session_key = "session_key"

client = ChatClient(channel_id)
queue = collections.deque()
thread = None


async def _speak_text(text: str):
    communicate = edge_tts.Communicate(text, voice="ko-KR-Neural2")

    mp3_data = io.BytesIO()
    async for chunk in communicate.stream():
        mp3_data.write(chunk)
    mp3_data.seek(0)

    audio = pydub.AudioSegment.from_file(mp3_data, format="mp3")
    pydub.playback.play(audio)


async def _speak_with_edge_tts():
    while queue:
        text = queue.popleft()
        await _speak_text(text)


def start_edge_tts_thread():
    global thread

    def run_loop():
        asyncio.run(_speak_with_edge_tts())

    thread = threading.Thread(target=run_loop)
    thread.start()


@client.event
async def on_connect():
    print("Ready bot.")


@client.event
async def on_chat(message: ChatMessage):
    queue.append(message.content)
    if thread is None or not thread.is_alive():
        start_edge_tts_thread()


client.run(authorization_key, session_key)