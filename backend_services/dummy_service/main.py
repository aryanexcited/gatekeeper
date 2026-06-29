from fastapi import FastAPI
app = FastAPI(title="Dummy Backend")

@app.get("/dummy/ping")
def ping():
    return {"message": "pong from dummy service"}

@app.get("/dummy/echo/{text}")
def echo(text: str):
    return {"you_said": text}