import asyncio
from starlette.responses import StreamingResponse

def sse_response(generator):
    return StreamingResponse(generator(), media_type="text/event-stream")

async def sse_generator(request, log_buffer, sleep=1):
    while True:
        if await request.is_disconnected():
            break
        for line in log_buffer.flush():
            yield f"data: {line}\n\n"
        await asyncio.sleep(sleep)
