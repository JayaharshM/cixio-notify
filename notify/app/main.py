from fastapi import FastAPI

app = FastAPI(title="Notification Service API")

@app.get("/")
def read_root():
    return {"message": "Welcome to the Notification Service API"}
