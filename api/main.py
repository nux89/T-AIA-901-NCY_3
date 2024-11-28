from fastapi import FastAPI

app = FastAPI()

app = FastAPI()

# Configuration Google Cloud Speech-to-Text
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "path_to_your_google_credentials.json"


@app.get("/")
async def root():
    return {"message": "Hello World"}