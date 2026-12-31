
from fastapi import APIRouter, UploadFile
from pathlib import Path
from config.config import settings
import shutil
from uuid import uuid4

router = APIRouter()

@router.post('/upload')
async def upload_file(file:UploadFile):

  path = Path(settings.INTERNAL_SOURCE_FILE)
  path.mkdir(parents=True, exist_ok=True)

  file_name = Path(file.filename).name
  file_id = str(uuid4())
  orginal_file = f'{file_id}_{file_name}'
  file_path = path/orginal_file

  context =await file.read()
  
  with open(file_path,"wb") as f: 
    
    f.write(context)
  await file.close()
  return {
        "message": "File uploaded successfully",
        "filename": file.filename,
        "path": file_path
    }
