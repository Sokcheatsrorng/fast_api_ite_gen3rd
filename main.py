
from fastapi import FastAPI
from controller import auth_controller

app = FastAPI(title="Fast API")

app.include_router(auth_controller.router, prefix="/api/v1/auth", tags=['auth'])


