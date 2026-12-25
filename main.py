from fastapi import FastAPI
from api.crawl import router
import uvicorn

app = FastAPI()
app.include_router(router=router)


if __name__ == "__main__":
    uvicorn.run(app="main:app", reload_excludes="downloads/", reload=True)
