from app.utils.enums import document_models
from pydantic import BaseModel
import json


async def validate_data(data: str, doc_type: str):
    doc_data = json.loads(data)
    model: BaseModel = document_models.get(doc_type)
    doc_data = doc_data.get("values", {}) if isinstance(doc_data.get("values", {}), dict) else {}
    model_obj = model(**doc_data)
    return {"values": model_obj.model_dump()}