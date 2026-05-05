from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import dashboard
from app.core.exceptions import ErrorHandlerMiddleware
from app.core.database import engine, Base
import uvicorn

app = FastAPI(
    title="codeifyVL api",
    description="Backend para dashboard de análise de Merge Requests",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Error Handler
app.add_middleware(ErrorHandlerMiddleware)

# Routers
app.include_router(dashboard.router, prefix="/api/v1")

@app.on_event("startup")
async def startup():
    # Cria as tabelas se não existirem (simplificado para o teste)
    async with engine.begin() as conn:
        # await conn.run_sync(Base.metadata.drop_all) # Cuidado: limpa tudo
        await conn.run_sync(Base.metadata.create_all)

@app.get("/")
async def root():
    return {"message": "codeifyVL api is running", "docs": "/docs"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
