from fastapi import FastAPI

app = FastAPI(title="Bill Splitting API")


#@app.get("/health") line registers the health function on that object (app)
@app.get("/health")                           # @app.get() is a decorator
                                              # whenever a GET request is sent to /health
                                              # the function below is ran
def health(): 
    return {"status" : "nope"}