import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.responses import HTMLResponse


from app.api.websocket import manager
from app.crew.runner import run_crew_execution

app = FastAPI()

# Ler o template HTML (caminho relativo simples para o exemplo)
TEMPLATE_PATH = os.path.join(os.path.dirname(__file__), "templates", "index.html")

@app.get("/")
async def get():
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        return HTMLResponse(f.read())

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text() # Mantém conexão viva
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.post("/start")
async def start_process(topic: str, background_tasks: BackgroundTasks):
    # Roda o Crew em background thread para não bloquear a API
    background_tasks.add_task(run_crew_execution, topic)
    return {"status": "Processing started"}


if __name__ == "__main__":
    import uvicorn
    # Executa a aplicação
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)