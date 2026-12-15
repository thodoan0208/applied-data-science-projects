"""Run from this project directory: uvicorn api:app."""
from pathlib import Path
import os
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
app=FastAPI(title="Repeat Purchase Prediction",version="1.0")
class Customer(BaseModel):
    recency: float=Field(ge=0)
    frequency: int=Field(ge=1)
    monetary: float=Field(ge=0)
    avg_order_value: float=Field(ge=0)
@app.get("/health")
def health():
    return {"model_exists":Path(os.getenv("MODEL_PATH","results/model.joblib")).is_file()}
@app.post("/predict")
def predict(customer:Customer):
    path=Path(os.getenv("MODEL_PATH","results/model.joblib"))
    if not path.is_file(): raise HTTPException(503,"Train model first")
    row=customer.model_dump() if hasattr(customer,"model_dump") else customer.dict()
    if abs(row["monetary"]/row["frequency"]-row["avg_order_value"])>.05: raise HTTPException(422,"Inconsistent average order value")
    model=joblib.load(path)
    p=float(model.predict_proba(pd.DataFrame([row]))[0,1])
    return {"repeat_purchase_probability_90d":p}
