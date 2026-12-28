
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Fast API")

class UserUpdateRequest(BaseModel):
  name: str
  gender: str
  position: str | None


@app.get('/')
def hello_world():
  return {
     'message': 'First Day of Fast API'
  }

@app.post('/users')
def create_users(users: UserUpdateRequest):
  return {
    "name": users.name,
    "gender": users.gender,
    "position": users.position
  }

@app.put('/users/{id}')
def update_user_by_id(id:int, user_update_request:UserUpdateRequest):
  if id == 1:
    return {
       "name": user_update_request.name,
       "gender": user_update_request.gender,
       "position": user_update_request.position
    }
  else:
    return f'UserID {id} is not found!'

