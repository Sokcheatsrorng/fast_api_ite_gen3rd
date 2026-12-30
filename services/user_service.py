
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from config.security import hash_password, verify_password
from model.users import User
from schema.users import ChangePassword, UserUpdate
# from repositories.user_repositories import get_user_by_id
from config.exception.errors import EmailAlreadyRegistered, WrongCurrentPassword, IncorrectConfirmPassword



def update_profile(db: Session, user: User, data: UserUpdate) -> User:
    user.name = data.name.strip()
    user.email = str(data.email).strip().lower()
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise EmailAlreadyRegistered from exc
    db.refresh(user)
    return user


def change_password(db: Session, user: User, data: ChangePassword) -> None:
    if not verify_password(data.current_password, user.hashed_password):
        raise WrongCurrentPassword
    
    if data.new_password != data.confirm_password:
        raise IncorrectConfirmPassword
    user.hashed_password = hash_password(data.new_password)
    db.commit()


def delete_account(db: Session, user: User) -> None:
    db.delete(user)
    db.commit()