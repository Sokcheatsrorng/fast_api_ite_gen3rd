
from fastapi import FastAPI
from controller import auth_controller, users_controller,file_upload_controller,analyze_controller

app = FastAPI(title="Fast API")

app.include_router(auth_controller.router, prefix="/api/v1/auth", tags=['auth'])

app.include_router(users_controller.router, prefix='/api/v1/users', tags=['users'])

app.include_router(file_upload_controller.router, prefix='/api/v1/upload', tags=['upload'])

app.include_router(analyze_controller.router)


