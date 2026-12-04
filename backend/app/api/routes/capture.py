"""Authenticated host capture controls and durable, idempotent flow ingestion."""
import hmac
import json
import os
import socket
import sqlite3
import subprocess
import sys
import threading
from functools import lru_cache
from pathlib import Path
from typing import Literal
from uuid import UUID

import joblib
import pandas as pd
from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field, IPvAnyAddress

from backend.app.config import settings
from ml.train_capture import FEATURES


def authorize(authorization: str = Header("")):
    token = os.environ.get("NETSHIELD_CAPTURE_TOKEN")
    if not token or not hmac.compare_digest(authorization.encode(), ("Bearer " + token).encode()):
        raise HTTPException(401, "A capture operator token is required.")


router = APIRouter(prefix="/capture", dependencies=[Depends(authorize)])
lock = threading.Lock()
process = None
selected = None


def state_dir():
    directory = Path(os.environ.get("NETSHIELD_STATE_DIR", Path.home() / ".netshield"))
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    return directory


class Flow(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    id: UUID
    source: Literal["live_capture", "pcap"]
    timestamp: float = Field(ge=0)
    src_ip: IPvAnyAddress
    dst_ip: IPvAnyAddress
    src_port: int = Field(ge=0, le=65535)
    dst_port: int = Field(ge=0, le=65535)
    proto: str = Field(max_length=20)
    dur: float = Field(ge=0)
    spkts: int = Field(ge=0)
    dpkts: int = Field(ge=0)
    sbytes: int = Field(ge=0)
    dbytes: int = Field(ge=0)
    sttl: int = Field(ge=0, le=255)
    dttl: int = Field(ge=0, le=255)


def database():
    db = sqlite3.connect(state_dir() / "predictions.sqlite", timeout=10)
    db.execute("CREATE TABLE IF NOT EXISTS receipts(id TEXT PRIMARY KEY, source TEXT, flow TEXT, prediction INTEGER, probability REAL)")
    return db


@lru_cache(maxsize=1)
def classifier():
    return joblib.load(Path(settings.MODELS_DIR) / "capture_tree.joblib")


@router.post("/flows")
def receive(flow: Flow):
    payload = flow.model_dump_json()
    db = database()
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            old = db.execute("SELECT flow,prediction FROM receipts WHERE id=?", (str(flow.id),)).fetchone()
            if old:
                if old[0] != payload:
                    raise HTTPException(409, "Flow ID already used for different measurements.")
                return {"prediction": old[1]}
            frame = pd.DataFrame([flow.model_dump()], columns=FEATURES)
            probability = float(classifier().predict_proba(frame)[0, 1])
            prediction = int(probability > 0.5)
            db.execute("INSERT INTO receipts VALUES (?,?,?,?,?)",
                       (str(flow.id), flow.source, payload, prediction, probability))
            return {"prediction": prediction}
    finally:
        db.close()


class Selection(BaseModel):
    interface: str


@router.get("/interfaces")
def interfaces():
    if os.environ.get("NETSHIELD_HOST_CONTROL") != "1":
        return {"interfaces": []}
    return {"interfaces": [name for _, name in socket.if_nameindex()]}


@router.post("/start", status_code=202)
def start(body: Selection):
    global process, selected
    if os.environ.get("NETSHIELD_HOST_CONTROL") != "1" or os.geteuid() == 0:
        raise HTTPException(403, "Enable host control on a non-root host backend.")
    if body.interface not in interfaces()["interfaces"]:
        raise HTTPException(422, "Unknown network interface.")
    with lock:
        if process and process.poll() is None:
            raise HTTPException(409, "Collector is already active.")
        selected = body.interface
        path = state_dir() / "capture-status.json"
        path.unlink(missing_ok=True)
        process = subprocess.Popen([sys.executable, "-m", "collector.live_capture", "-i", selected,
                                    "--parent-pid", str(os.getpid()), "--status-file", str(path), "--api-url",
                                    os.getenv("NETSHIELD_CAPTURE_API", "http://127.0.0.1:8000")],
                                   cwd=settings.BASE_DIR)
    return {"state": "starting"}


@router.post("/stop")
def stop():
    with lock:
        if process and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                raise HTTPException(503, "Collector is still shutting down.")
    return {"state": "stopped"}


@router.get("/status")
def status():
    with lock:
        result = {"state": "stopped", "interface": selected}
        if process:
            try:
                result.update(json.loads((state_dir() / "capture-status.json").read_text()))
            except FileNotFoundError:
                result["state"] = "starting"
            rc = process.poll()
            if rc is not None:
                result["state"] = "error" if rc else "stopped"
                result["exit_code"] = rc
        return result


@router.get("/stats")
def stats(source: Literal["live_capture", "pcap"] = "live_capture"):
    db = database()
    try:
        count, attacks = db.execute("SELECT count(*),coalesce(sum(prediction),0) FROM receipts WHERE source=?", (source,)).fetchone()
        rows = db.execute("SELECT flow,prediction,probability FROM receipts WHERE source=? ORDER BY rowid DESC LIMIT 50", (source,))
        return {"total": count, "attacks": attacks, "normal": count-attacks,
                "recent": [dict(json.loads(flow), prediction=p, attack_probability=prob, model="capture_tree")
                           for flow, p, prob in rows]}
    finally:
        db.close()
