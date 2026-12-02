import asyncio
import json
from boardState import board_state
from checkmate import check_game_end

HOST, PORT = "127.0.0.1", 10000

async def handle_client(reader, writer):
    while data := await reader.read(1024):   # waits without blocking other clients
        writer.write(data)               # like echo
        await writer.drain()             # Is a coroutine that is needed for .write so it doesn't overflow the buffer
    writer.close()

async def run_server():
    server = await asyncio.start_server(handle_client, HOST, PORT)
    print(f'Listening on port: {PORT}')
    async with server:
        await server.serve_forever()

asyncio.run(run_server())
# Hadi's helper: runs check_end off the event loop via a thread 
async def handle_check_end_request(data, writer):
    try:
        msg = json.loads(data.decode().strip())
        if msg.get("action") != "check_end":
            return False
        res = await asyncio.to_thread(
            check_game_end, msg.get("board", board_state), msg.get("turn", 1)
        )
        writer.write((json.dumps(res) + "\n").encode())
        await writer.drain()
        writer.close()
        await writer.wait_closed()
        return True
    except Exception:
        return False
