from fastapi import FastAPI
from pydantic import BaseModel
from src.api import router

app = FastAPI()
app.include_router(router)


@app.get("/")
def read_root():
    return {"Hello": "World"}
