"""Small educational firewall-action API. Run: uvicorn app:app --port 8000"""
import json
import sqlite3
from contextlib import closing, asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from uuid import uuid4

import joblib
import pandas as pd
from fastapi import FastAPI, Request, Query
from pydantic import BaseModel, Field, ConfigDict

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "requests.db"
Action = Literal["allow", "deny", "drop"]


class Features(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_port: int = Field(alias="Source Port", ge=0, le=65535)
    destination_port: int = Field(alias="Destination Port", ge=0, le=65535)
    nat_source_port: int = Field(alias="NAT Source Port", ge=0, le=65535)
    nat_destination_port: int = Field(alias="NAT Destination Port", ge=0, le=65535)
    bytes_total: int = Field(alias="Bytes", ge=0)
    bytes_sent: int = Field(alias="Bytes Sent", ge=0)
    bytes_received: int = Field(alias="Bytes Received", ge=0)
    packets: int = Field(alias="Packets", ge=0)
    elapsed_time: float = Field(alias="Elapsed Time (sec)", ge=0, allow_inf_nan=False)
    pkts_sent: int = Field(ge=0)
    pkts_received: int = Field(ge=0)


class PredictionInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    features: Features
    expected_action: Action | None = None  # Optional ground truth for the demo only.


def connect():
    connection = sqlite3.connect(DB_PATH, timeout=30)
    connection.row_factory = sqlite3.Row
    return connection


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Only load the trusted model exported from your own notebook.
    app.state.model = joblib.load(BASE_DIR / "firewall_model.joblib")
    schema = set(Features.model_json_schema()["properties"])
    if set(app.state.model.feature_names_in_) != schema:
        raise ValueError("Model features do not match the API schema. Check X_train.columns.")
    if set(app.state.model.classes_) != {"allow", "deny", "drop"}:
        raise ValueError("Expected a model trained on allow, deny and drop.")
    with closing(connect()) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("""CREATE TABLE IF NOT EXISTS predictions (
            seq INTEGER PRIMARY KEY AUTOINCREMENT,
            request_id TEXT NOT NULL UNIQUE,
            timestamp TEXT NOT NULL,
            client_ip TEXT,
            endpoint TEXT NOT NULL,
            prediction TEXT NOT NULL,
            expected_action TEXT,
            features TEXT NOT NULL
        )""")
        db.execute("CREATE INDEX IF NOT EXISTS idx_prediction ON predictions(prediction, seq)")
        db.commit()
    yield


app = FastAPI(title="Firewall Action Classifier", lifespan=lifespan)


@app.get("/")
def home():
    return {"message": "Firewall API is running", "docs": "/docs"}


@app.post("/predict")
def predict(data: PredictionInput, request: Request):
    model = request.app.state.model
    features = data.features.model_dump(by_alias=True)
    # Match exactly the column order used during model training.
    frame = pd.DataFrame([features], columns=model.feature_names_in_)
    prediction = str(model.predict(frame)[0])

    record = {
        "request_id": str(uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "client_ip": request.client.host if request.client else None,
        "endpoint": request.url.path,
        "prediction": prediction,
        "expected_action": data.expected_action,
        "features": features,
    }
    with closing(connect()) as db:
        db.execute("""INSERT INTO predictions
            (request_id, timestamp, client_ip, endpoint, prediction, expected_action, features)
            VALUES (?, ?, ?, ?, ?, ?, ?)""", (
            record["request_id"], record["timestamp"], record["client_ip"],
            record["endpoint"], prediction, data.expected_action, json.dumps(features)
        ))
        db.commit()
    return record


@app.get("/stats")
def stats():
    with closing(connect()) as db:
        rows = db.execute("SELECT prediction, COUNT(*) AS n FROM predictions GROUP BY prediction").fetchall()
        comparison = db.execute("""SELECT COUNT(expected_action) AS labeled,
            COALESCE(SUM(CASE WHEN prediction = expected_action THEN 1 ELSE 0 END), 0) AS correct
            FROM predictions""").fetchone()
    counts = {"allow": 0, "deny": 0, "drop": 0}
    for row in rows:
        counts[row["prediction"]] = row["n"]
    return {"total": sum(counts.values()), "counts": counts,
            "labeled": comparison["labeled"], "correct": comparison["correct"]}


@app.get("/logs")
def logs(group: Literal["all", "allow", "rejected", "deny", "drop"] = "all",
         page: int = Query(1, ge=1), limit: int = Query(50, ge=1, le=200)):
    where, params = "", ()
    if group == "rejected":
        where = " WHERE prediction IN (?, ?)"
        params = ("deny", "drop")
    elif group != "all":
        where = " WHERE prediction = ?"
        params = (group,)
    with closing(connect()) as db:
        # Read count and page from the same database snapshot.
        db.execute("BEGIN")
        total = db.execute("SELECT COUNT(*) FROM predictions" + where, params).fetchone()[0]
        rows = db.execute("SELECT * FROM predictions" + where +
                          " ORDER BY seq DESC LIMIT ? OFFSET ?",
                          (*params, limit, (page - 1) * limit)).fetchall()
    records = []
    for row in rows:
        record = dict(row)
        record["features"] = json.loads(record["features"])
        records.append(record)
    return {"total": total, "page": page, "limit": limit, "records": records}
