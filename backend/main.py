from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import score, portfolio

app = FastAPI(title="MF Money Mentor API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(score.router, prefix="/api", tags=["Health Score"])
app.include_router(portfolio.router, prefix="/api", tags=["Portfolio"])

@app.get("/")
def root():
    return {"status": "MF Money Mentor API is running"}
