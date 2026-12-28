
from sqlalchemy import select
from config.session import Session
from model.users import User
from pydantic import EmailStr


def get_user_by_email(db: Session, email: EmailStr)-> User | None :
  return db.scalar(select (User).where(User.email == email))

# get user by id 
def get_user_by_id(db:Session, user_id:int) -> User:
  return db.get(User,user_id)