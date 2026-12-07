from fastapi import FastAPI

app = FastAPI(title="Pedidos-IA")


@app.get("/health")
async def health() -> dict [str, str]:
    return {"message": "Estoy vivo"}