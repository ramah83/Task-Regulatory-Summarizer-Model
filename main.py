from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from api.routes import router, initialize_pipeline
from config import API_HOST, API_PORT
import uvicorn

app = FastAPI(
    title="Finsentsis Regulation Intelligence API",
    description="regulation extraction and analysis",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(router, prefix="/api")

@app.get("/")
async def root():
    return FileResponse("static/index.html")

@app.on_event("startup")
async def startup_event():
    print("Server starting up...")
    pass

if __name__ == "__main__":
    uvicorn.run(app, host=API_HOST, port=API_PORT)
