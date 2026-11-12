from fastapi import FastAPI

from app.modules.plt.router import router as plt_router

# Interactive docs and the schema URL are off by default (secure default for now).
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

app.include_router(plt_router, prefix="/v1")
