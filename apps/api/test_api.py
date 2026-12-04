from fastapi import FastAPI
import uvicorn

app = FastAPI()

# Import the actual app
from main import app

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
