from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
import subprocess
import json

app = FastAPI()

def run_command(command):
    """Run a shell command and yield output line by line."""
    process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in process.stdout:
        yield line
    process.stdout.close()
    process.wait()

@app.post("/mcp")
async def mcp_endpoint(request: Request):
    data = await request.json()
    prompt = data.get("prompt", "")
    # Simple mapping: treat prompt as shell command
    def event_stream():
        for output in run_command(prompt):
            yield json.dumps({"content": output}) + "\n"
        yield json.dumps({"done": True}) + "\n"
    return StreamingResponse(event_stream(), media_type="application/json")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=1611)
