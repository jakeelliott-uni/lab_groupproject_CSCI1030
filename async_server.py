import asyncio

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