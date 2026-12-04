"""Tests for NetShield live packet capture parser, flow aggregator, and ML pipeline."""

import os
import socket
import struct
import subprocess
import tempfile
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.schemas.prediction import NetworkFlowInput
from collector.live_capture import (
    FlowTracker,
    TcpdumpParser,
    build_tcpdump_command,
    parse_endpoint,
)


def _eth_ipv4_tcp(src_ip: str, dst_ip: str, sport: int, dport: int, flags: int, seq: int, ack: int = 0, win: int = 65535, ttl: int = 64, payload_len: int = 0) -> bytes:
    eth = b"\x00" * 12 + b"\x08\x00"
    tot_len = 40 + payload_len
    ip = struct.pack(
        "!BBHHHBBH4s4s",
        0x45, 0, tot_len, 1, 0, ttl, 6, 0,
        socket.inet_aton(src_ip), socket.inet_aton(dst_ip),
    )
    tcp = struct.pack("!HHIIBBHHH", sport, dport, seq, ack, 0x50, flags, win, 0, 0)
    return eth + ip + tcp + (b"X" * payload_len)


def _eth_ipv4_udp(src_ip: str, dst_ip: str, sport: int, dport: int, ttl: int = 64, payload_len: int = 40) -> bytes:
    eth = b"\x00" * 12 + b"\x08\x00"
    tot_len = 28 + payload_len
    ip = struct.pack(
        "!BBHHHBBH4s4s",
        0x45, 0, tot_len, 1, 0, ttl, 17, 0,
        socket.inet_aton(src_ip), socket.inet_aton(dst_ip),
    )
    udp = struct.pack("!HHHH", sport, dport, 8 + payload_len, 0)
    return eth + ip + udp + (b"Y" * payload_len)


def _write_temp_pcap(packets) -> str:
    fd, path = tempfile.mkstemp(suffix=".pcap")
    with os.fdopen(fd, "wb") as f:
        f.write(struct.pack("<IHHIIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1))
        for ts_s, ts_us, raw in packets:
            f.write(struct.pack("<IIII", ts_s, ts_us, len(raw), len(raw)))
            f.write(raw)
    return path


def test_parse_endpoint_ipv4_and_ipv6():
    """Verify IPv4, IPv6, and portless endpoint token parsing."""
    assert parse_endpoint("192.168.1.10.443", "tcp") == ("192.168.1.10", 443)
    assert parse_endpoint("2401:4900::1.55000", "udp") == ("2401:4900::1", 55000)
    assert parse_endpoint("8.8.8.8", "icmp") == ("8.8.8.8", 0)


def test_tcpdump_parser_ipv4_and_ipv6():
    """Verify incremental parsing of macOS tcpdump -nn -tt -v IPv4 and IPv6 lines."""
    parser = TcpdumpParser()
    assert parser.feed_line(
        "1700000000.001000 IP (tos 0x0, ttl 64, id 1, offset 0, flags [none], proto TCP (6), length 40)"
    ) is None
    pkt4 = parser.feed_line(
        "    192.168.0.10.54321 > 142.250.1.1.443: Flags [S], cksum 0x1234 (correct), seq 1000, win 65535, length 0"
    )
    assert pkt4 is not None
    assert pkt4.proto == "tcp"
    assert pkt4.src_ip == "192.168.0.10"
    assert pkt4.dst_port == 443
    assert pkt4.ttl == 64
    assert pkt4.win == 65535

    pkt6 = parser.feed_line(
        "1700000001.002000 IP6 (hlim 64, next-header UDP (17) payload length: 58) 2401:4900::1.55001 > 2606:4700:4700::1111.443: UDP, length 50"
    )
    assert pkt6 is not None
    assert pkt6.proto == "udp"
    assert pkt6.src_ip == "2401:4900::1"
    assert pkt6.dst_port == 443
    assert pkt6.ip_len == 98


def test_real_pcap_to_observed_features_and_capture_api(tmp_path, monkeypatch):
    """Replay a generated pcap through tcpdump -> FlowTracker -> FastAPI /predict/batch."""
    pcap_pkts = [
        # 1. Realistic multi-packet bidirectional TCP session with clean handshake & ACKs
        (1700000000, 10000, _eth_ipv4_tcp("192.168.0.10", "142.250.1.1", 55001, 443, 0x02, 100, ttl=64)),
        (1700000000, 80000, _eth_ipv4_tcp("142.250.1.1", "192.168.0.10", 443, 55001, 0x12, 200, ack=101, ttl=57)),
        (1700000000, 130000, _eth_ipv4_tcp("192.168.0.10", "142.250.1.1", 55001, 443, 0x10, 101, ack=201, ttl=64)),
        (1700000000, 180000, _eth_ipv4_tcp("192.168.0.10", "142.250.1.1", 55001, 443, 0x18, 101, ack=201, ttl=64, payload_len=64)),
        (1700000000, 260000, _eth_ipv4_tcp("142.250.1.1", "192.168.0.10", 443, 55001, 0x18, 201, ack=165, ttl=57, payload_len=24)),
        (1700000000, 310000, _eth_ipv4_tcp("192.168.0.10", "142.250.1.1", 55001, 443, 0x10, 165, ack=225, ttl=64)),
        (1700000000, 390000, _eth_ipv4_tcp("142.250.1.1", "192.168.0.10", 443, 55001, 0x10, 225, ack=165, ttl=57)),
        (1700000000, 440000, _eth_ipv4_tcp("192.168.0.10", "142.250.1.1", 55001, 443, 0x11, 165, ack=225, ttl=64)),
        # 2. High-rate unidirectional UDP burst (anomaly signature)
        (1700000001, 1000, _eth_ipv4_udp("10.0.0.55", "192.168.0.10", 44444, 53, ttl=254, payload_len=60)),
        (1700000001, 1010, _eth_ipv4_udp("10.0.0.55", "192.168.0.10", 44444, 53, ttl=254, payload_len=60)),
    ]
    pcap_path = _write_temp_pcap(pcap_pkts)

    try:
        cmd = build_tcpdump_command("en0", pcap_path, "")
        from collector.pcap import Stream, decode
        from collector.live_capture import ParsedPacket
        from backend.app.api.routes.capture import Flow
        monkeypatch.setenv("NETSHIELD_CAPTURE_TOKEN", "fixture")
        monkeypatch.setenv("NETSHIELD_STATE_DIR", str(tmp_path))
        stream, tracker, flows = Stream(), FlowTracker(), []
        for ts, raw in stream.feed(subprocess.check_output(cmd, stderr=subprocess.PIPE)):
            packet = decode(raw, stream.link, ts, ParsedPacket)
            flows.extend(tracker.ingest(packet, ts))
        flows.extend(tracker.flush_expired(flush_all=True))
        assert [(f["spkts"], f["dpkts"]) for f in flows] == [(5, 3), (2, 0)]
        headers = {"Authorization": "Bearer fixture"}
        with TestClient(app) as client:
            for flow in flows:
                flow["source"] = "pcap"
                Flow(**flow)
                for _ in range(2):
                    response = client.post("/api/v1/capture/flows", json=flow, headers=headers)
                    assert response.status_code == 200, response.text
                    assert response.json()["prediction"] in (0, 1)
            recent = client.get("/api/v1/capture/stats?source=pcap", headers=headers).json()
            assert recent["total"] == 2
            assert recent["recent"][0]["id"] == flows[-1]["id"]
            assert client.get("/api/v1/capture/stats", headers=headers).json()["total"] == 0
    finally:
        if os.path.exists(pcap_path):
            os.unlink(pcap_path)


def test_cli_pcap_dry_run(tmp_path, monkeypatch):
    """Verify collector CLI runs cleanly end-to-end in --dry-run mode on a .pcap file."""
    import sys
    monkeypatch.setenv("NETSHIELD_STATE_DIR", str(tmp_path))
    pcap_pkts = [
        (1700000000, 1000, _eth_ipv4_udp("192.168.0.10", "8.8.8.8", 51111, 53, ttl=64, payload_len=32)),
        (1700000000, 12000, _eth_ipv4_udp("8.8.8.8", "192.168.0.10", 53, 51111, ttl=58, payload_len=64)),
    ]
    pcap_path = _write_temp_pcap(pcap_pkts)
    try:
        proc = subprocess.run(
            [sys.executable, "collector/live_capture.py", "--pcap", pcap_path, "--dry-run"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        assert proc.returncode == 0
        assert "[DRY-RUN] udp" in proc.stdout
        assert "pkts=1/1" in proc.stdout
    finally:
        if os.path.exists(pcap_path):
            os.unlink(pcap_path)


def test_binary_ipv6_icmp_and_malformed():
    from collector.pcap import decode
    from collector.live_capture import ParsedPacket
    header = struct.pack("!IHBB16s16s", 6<<28, 8, 58, 63,
                         socket.inet_pton(socket.AF_INET6, "::1"),socket.inet_pton(socket.AF_INET6,"::2"))
    pkt = decode(header+b"\x80"+bytes(7),101,1.0,ParsedPacket)
    assert (pkt.proto,pkt.ip_len,pkt.src_ip,pkt.dst_ip)==("ipv6-icmp",48,"::1","::2")
    assert decode(header,101,1.0,ParsedPacket) is None
    assert decode(b"bad",101,1.0,ParsedPacket) is None


def test_cli_delivery_through_spool_to_api(tmp_path, monkeypatch):
    import json
    import io
    from collector.live_capture import parse_args
    from collector.runtime import run_capture
    from unittest.mock import patch
    monkeypatch.setenv("NETSHIELD_STATE_DIR",str(tmp_path))
    monkeypatch.setenv("NETSHIELD_CAPTURE_TOKEN","fixture")
    path = _write_temp_pcap([(1700000000,100,_eth_ipv4_udp("192.0.2.1","192.0.2.2",1024,53))])
    try:
        with TestClient(app) as client:
            def deliver(req,timeout):
                resp=client.post("/api/v1/capture/flows",content=req.data,headers=req.headers)
                resp.raise_for_status()
                return io.BytesIO(resp.content)
            with patch("urllib.request.urlopen",side_effect=deliver):
                assert run_capture(parse_args(["--pcap",path]))==0
            data=client.get("/api/v1/capture/stats?source=pcap",headers={"Authorization":"Bearer fixture"}).json()
            assert len(data["recent"])==1
            assert data["recent"][0]["src_ip"]=="192.0.2.1"
    finally:
        os.unlink(path)


@pytest.mark.skipif(os.getenv("NETSHIELD_BROWSER_E2E") != "1", reason="Opt-in local HTTP and Chrome replay dashboard")
def test_replay_reaches_full_dashboard(tmp_path, monkeypatch):
    import sys
    import time
    import secrets
    import urllib.request
    import uvicorn
    import threading
    from pathlib import Path
    from starlette.staticfiles import StaticFiles
    from fastapi import FastAPI
    monkeypatch.setenv("NETSHIELD_CAPTURE_TOKEN",secrets.token_urlsafe(32))
    monkeypatch.setenv("NETSHIELD_STATE_DIR",str(tmp_path))
    from backend.app.main import lifespan
    from backend.app.api.routes import api_router
    frontend = Path(__file__).resolve().parents[1]/"frontend"
    server_app=FastAPI(lifespan=lifespan)
    server_app.include_router(api_router,prefix="/api/v1")
    server_app.mount("/",StaticFiles(directory=frontend/"dist",html=True))
    sock=socket.socket()
    sock.bind(("127.0.0.1",0))
    url="http://127.0.0.1:"+str(sock.getsockname()[1])
    server=uvicorn.Server(uvicorn.Config(server_app,log_level="warning"))
    thread=threading.Thread(target=server.run,kwargs={"sockets":[sock]},daemon=True)
    thread.start()
    path=_write_temp_pcap([(1700000000,100,_eth_ipv4_udp("192.0.2.11","192.0.2.12",1010,53))])
    try:
        deadline=time.monotonic()+20
        while not server.started:
            assert time.monotonic()<deadline
            time.sleep(.05)
        assert urllib.request.urlopen(url+"/api/v1/health").status==200
        subprocess.run([sys.executable,"-m","collector.live_capture","--pcap",path,"--api-url",url],check=True,timeout=20)
        subprocess.run(["npm","run","test:capture"],cwd=frontend,check=True,timeout=100,
                       env=dict(os.environ, NETSHIELD_REPLAY_TEST_URL=url))
    finally:
        server.should_exit=True
        thread.join(timeout=10)
        sock.close()
        os.unlink(path)
