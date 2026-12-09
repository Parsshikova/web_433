from fastapi import FastAPI
from contextlib import asynccontextmanager
from db import engine, Base
from routers.chat import router as chat_router

# импортируем модели, чтобы SQLAlchemy узнал о таблицах до create_all
from models.user_session import UserSession
from models.user_message import UserMessage


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(
    title="Chat с локальной моделью через LM Studio",
    lifespan=lifespan,
)
app.include_router(chat_router)


@app.get("/")
async def root():
    return {
        "message": "Hello world!"
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
