from fastapi import APIRouter,Depends, HTTPException, status, Response
from schema.users import UserPublic, UserUpdate, ChangePassword
from model.users import User
from config.deps import get_current_user
from config.session import Session, get_db
from services.user_service import update_profile, change_password, delete_account
from config.exception.errors import EmailAlreadyRegistered, WrongCurrentPassword, IncorrectConfirmPassword


router = APIRouter()

@router.get('/me', response_model=UserPublic)
def get_me(current_user: User = Depends(get_current_user)):
  return current_user

# @router.put("/me", response_class=UserPublic)
# def update_profile(
#   update_data: UserUpdate,
#   db: Session = Depends(get_db),
#   current_user: User = Depends(get_current_user)):
  
#   try: 
#     return update_profile(update_data, db,current_user)
#   except EmailAlreadyRegistered:
#     raise HTTPException(status_code=409, detail = "Email is already registerd")

@router.put("/changed_password", status_code= status.HTTP_204_NO_CONTENT)
def update_password(
  data: ChangePassword,
  current_user: User = Depends(get_current_user),
  db: Session = Depends(get_db)
): 
  try: 
    change_password(db, current_user, data)
  except WrongCurrentPassword:
    raise HTTPException(status_code=400, detail="Current password is not correct")
  except IncorrectConfirmPassword:
    raise HTTPException(status_code=400, detail="Confirm Password did not match")
  return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_account(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    delete_account(db, current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
