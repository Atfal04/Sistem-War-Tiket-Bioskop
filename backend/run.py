import uvicorn

if __name__ == "__main__":
    uvicorn.run("main:create_app", factory=True, port=8000, reload=True)
