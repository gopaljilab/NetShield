import os
import socket
import time
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.api.routes import capture
from collector.live_capture import FlowTracker, ParsedPacket, detect_default_interface
from backend.app.schemas.prediction import NetworkFlowInput


@pytest.mark.parametrize("raw", [0, 1, 2, 4])
def test_raw_dataset_codes(raw):
    field = NetworkFlowInput.model_fields["is_ftp_login"]
    from pydantic import TypeAdapter
    assert TypeAdapter(field.annotation).validate_python(raw) == raw


def test_route_detection():
    with patch("socket.if_nameindex", return_value=[(1,"wlp2s0")]), patch("sys.platform","linux"), patch("subprocess.check_output", return_value="default via 10.0.0.1 dev wlp2s0"):
        assert detect_default_interface() == "wlp2s0"
    with patch("socket.if_nameindex", return_value=[(1,"en5")]), patch("sys.platform","darwin"), patch("subprocess.check_output", return_value="interface: en5"):
        assert detect_default_interface() == "en5"
    with patch("subprocess.check_output", side_effect=OSError):
        with pytest.raises(ValueError, match="Specify --interface"):
            detect_default_interface()


def packet(side, flags, seq, ack):
    a,b = ("::1","::2") if not side else ("::2","::1")
    return ParsedPacket(100,a,42,b,42,"tcp",60,0,64,flags,seq,10,ack)


def test_bidirectional_fin_and_retransmit():
    tracker = FlowTracker()
    for p in [packet(0,"F.",110,8),packet(0,"F.",110,8),packet(1,".",8,111),packet(1,"F.",8,111)]:
        assert tracker.ingest(p,0) == []
    flow, = tracker.ingest(packet(0,".",111,9),1)
    assert (flow["spkts"], flow["dpkts"]) == (3,2)
    assert tracker.ingest(packet(0,".",111,9),1.1) == []
    assert tracker.flush_expired(flush_all=True) == []


def test_reset_and_timeouts():
    tracker = FlowTracker(idle_timeout=2,active_timeout=3)
    assert tracker.ingest(packet(0,"R",0,0),0)[0]["spkts"] == 1
    for t in range(3):
        assert tracker.ingest(packet(0,"S" if t==0 else ".",1,1),t) == []
    assert tracker.flush_expired(3)[0]["spkts"] == 3
    tracker.ingest(packet(0,"S",1,0),5)
    assert tracker.flush_expired(7)[0]["spkts"] == 1


def test_management_auth_and_unavailable(monkeypatch):
    monkeypatch.setenv("NETSHIELD_CAPTURE_TOKEN","test")
    monkeypatch.setenv("NETSHIELD_HOST_CONTROL","1")
    headers={"Authorization":"Bearer test"}
    with TestClient(app) as client:
        assert client.get("/api/v1/capture/status").status_code == 401
        assert client.post("/api/v1/capture/start",json={"interface":"never-an-interface"},headers=headers).status_code == 422
        assert client.get("/api/v1/capture/interfaces",headers=headers).json()["interfaces"]


@pytest.mark.skipif(os.getenv("NETSHIELD_LIVE_SMOKE") != "1", reason="Opt-in authorized loopback capture")
def test_live_loopback(tmp_path, monkeypatch):
    import subprocess, sys
    from contextlib import closing
    iface = "lo0" if sys.platform=="darwin" else "lo"
    monkeypatch.setenv("NETSHIELD_STATE_DIR",str(tmp_path))
    with closing(socket.socket(socket.AF_INET,socket.SOCK_DGRAM)) as receiver:
        receiver.bind(("127.0.0.1",0))
        addr = receiver.getsockname()
        path = tmp_path/"status.json"
        proc = subprocess.Popen([sys.executable,"-m","collector.live_capture","--dry-run","--interface",iface,
                                 "--bpf",f"udp and dst port {addr[1]}","--status-file",str(path)])
        try:
            import json
            until=time.monotonic()+10
            while time.monotonic()<until:
                assert proc.poll() is None, "tcpdump could not open the loopback capture device"
                receiver.sendto(b"netshield smoke",addr)
                time.sleep(.2)
                if path.exists() and json.loads(path.read_text())["parsed"]:
                    break
            else:
                pytest.fail("No captured loopback UDP packet")
        finally:
            proc.terminate()
            proc.wait(timeout=8)
        assert json.loads(path.read_text())["flows"] > 0


def test_spool_recovers_after_restart_and_dead_letters(tmp_path, monkeypatch):
    from collector.spool import Spool
    from urllib.error import URLError, HTTPError
    import io
    def wait_for(predicate):
        until = time.monotonic()+5
        while not predicate():
            assert time.monotonic()<until
            time.sleep(.03)
    path = tmp_path/"spool.sqlite"
    with patch("urllib.request.urlopen",side_effect=URLError("offline")):
        first = Spool(path,"http://localhost","test",4,capacity=1)
        try:
            assert first.add({"id":"retry"})
            wait_for(lambda: first.db.execute("SELECT attempts FROM queue").fetchone()[0] == 1)
            assert not first.add({"id":"overflow"})
        finally:
            first.close()
    with patch("urllib.request.urlopen",return_value=io.BytesIO(b'{"prediction":0}')):
        second = Spool(path,"http://localhost","test",4)
        try:
            wait_for(lambda: second.counts()["pending"] == 0)
        finally:
            second.close()
    with patch("urllib.request.urlopen",side_effect=HTTPError("api",422,"invalid",{},None)):
        third = Spool(path,"http://localhost","test",4)
        try:
            third.add({"id":"invalid"})
            wait_for(lambda: third.counts()["dead_letters"] == 1)
        finally:
            third.close()


def test_every_saved_classifier_predicts_training_row():
    import pandas as pd
    from backend.app.config import settings
    from backend.app.services.model_service import model_service
    frame = pd.read_csv(settings.BASE_DIR/"dataset/UNSW_NB15_training-set.csv", nrows=1)
    record = frame.drop(columns=["id","attack_cat","label"])
    with TestClient(app) as client:
        for name in settings.ALLOWED_MODELS:
            response = client.post("/api/v1/predict",params={"model_name":name},json=record.iloc[0].to_dict())
            assert response.status_code == 200, response.text
            clf = model_service.get_model(name)[1]
            assert response.json()["prediction"] == int(clf.predict(model_service.get_preprocessor().transform(record))[0])


def test_capture_control_lifecycle(monkeypatch,tmp_path):
    from unittest.mock import Mock
    monkeypatch.setenv("NETSHIELD_CAPTURE_TOKEN","operator")
    monkeypatch.setenv("NETSHIELD_HOST_CONTROL","1")
    monkeypatch.setenv("NETSHIELD_STATE_DIR",str(tmp_path))
    monkeypatch.setattr(capture,"process",None)
    proc = Mock()
    proc.poll.return_value = None
    headers = {"Authorization":"Bearer operator"}
    with TestClient(app) as client, patch("subprocess.Popen",return_value=proc):
        interface = client.get("/api/v1/capture/interfaces",headers=headers).json()["interfaces"][0]
        def start():
            return client.post("/api/v1/capture/start",json={"interface":interface},headers=headers)
        assert start().status_code == 202
        assert start().status_code == 409
        assert client.get("/api/v1/capture/status",headers=headers).json()["state"]=="starting"
        (tmp_path/"capture-status.json").write_text('{"state":"running","packets":7}')
        assert client.get("/api/v1/capture/status",headers=headers).json()["packets"]==7
        assert client.post("/api/v1/capture/stop",headers=headers).status_code==200
        proc.terminate.assert_called_once()
        proc.poll.return_value=1
        assert client.get("/api/v1/capture/status",headers=headers).json()["state"]=="error"


def test_documented_features_match_training_and_model_contract():
    import csv
    import pandas as pd
    from backend.app.config import settings
    from backend.app.api.routes.capture import classifier
    from ml.train_capture import FEATURES
    from backend.app.services.model_service import model_service
    with open(settings.BASE_DIR/"dataset/UNSW_NB15_training-set.csv",encoding="utf-8-sig") as handle:
        columns = [name for name in next(csv.reader(handle)) if name not in ("id","attack_cat","label")]
    rows = (settings.BASE_DIR/"docs/capture-features.md").read_text().splitlines()
    documented = [line.split("|")[1].strip() for line in rows if line.startswith("| ")][1:]
    assert len(columns) == 42 and documented == columns
    assert list(classifier().feature_names_in_) == FEATURES
    with TestClient(app):
        preprocessor = model_service.get_preprocessor()
        assert set(preprocessor.numerical_cols + preprocessor.categorical_cols) == set(columns)
        frame=pd.read_csv(settings.BASE_DIR/"dataset/UNSW_NB15_training-set.csv",nrows=1)[columns]
        import numpy as np
        np.testing.assert_array_equal(preprocessor.transform(frame),preprocessor.transform(frame[columns[::-1]]))
