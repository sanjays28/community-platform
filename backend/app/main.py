from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config_loader import get_config
from app.modules.plt.router import router as plt_router


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    get_config()  # a bad config stops the process here, at start-up, with every problem listed
    yield


# Interactive docs and the schema URL are off by default (secure default for now).
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)

app.include_router(plt_router, prefix="/v1")
