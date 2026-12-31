import uuid

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from schema.analyze_schema import PredictRequest
from services import service_ml

router = APIRouter(prefix="/analysis", tags=["Analysis & ML"])


def _load_upload(file: UploadFile):
    try:
        return service_ml.read_csv(file.file.read(service_ml.MAX_BYTES + 1))
    except ValueError as e:
        raise HTTPException(400, str(e))


# Plain "def" so FastAPI runs CPU-heavy work in a thread pool
@router.post("/summary")
def summary(file: UploadFile = File(...)):
    return service_ml.summarize(_load_upload(file))


@router.post("/train")
def train(file: UploadFile = File(...), target: str = Form(...)):
    df = _load_upload(file)
    try:
        return service_ml.train(df, target)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/models/{model_id}")
def model_info(model_id: uuid.UUID):
    try:
        return service_ml.load(model_id)["info"]
    except FileNotFoundError as e:
        raise HTTPException(404, str(e))


@router.post("/models/{model_id}/predict")
def predict(model_id: uuid.UUID, body: PredictRequest):
    try:
        return {"predictions": service_ml.predict(model_id, body.records)}
    except FileNotFoundError as e:
        raise HTTPException(404, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))
