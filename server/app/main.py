from fastapi import FastAPI

app = FastAPI(title="Tilams Mahjong AI")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

