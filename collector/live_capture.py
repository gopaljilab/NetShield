#!/usr/bin/env python3
"""Host packet metadata capture, flow aggregation and PCAP replay."""

import argparse
import uuid
import logging
from collections import OrderedDict
from dataclasses import dataclass, field
import os
import re
import socket
import subprocess
import sys
import time
from typing import Dict, List, Optional, Tuple


PROTO_NUM_MAP: Dict[str, str] = {
    "1": "icmp",
    "6": "tcp",
    "17": "udp",
    "47": "gre",
    "58": "ipv6-icmp",
    "89": "ospf",
    "132": "sctp",
}

_IPV4_HDR_RE = re.compile(
    r"^(?P<ts>\d+\.\d+)\s+IP\s+\([^)]*\bttl\s+(?P<ttl>\d+)[^)]*\bproto\s+(?P<proto>[A-Za-z0-9_-]+)\s+\((?P<pnum>\d+)\)[^)]*\blength\s+(?P<length>\d+)"
)
_IPV6_LINE_RE = re.compile(
    r"^(?P<ts>\d+\.\d+)\s+IP6\s+\([^)]*\bhlim\s+(?P<ttl>\d+)[^)]*\bnext-header\s+(?P<proto>[A-Za-z0-9_-]+)\s+\((?P<pnum>\d+)\)[^)]*payload\s+length:\s+(?P<plen>\d+)\)\s+(?P<src>\S+)\s+>\s+(?P<dst>\S+?):(?:\s+(?P<rest>.*)|$)$"
)
_FLOW_LINE_RE = re.compile(
    r"^\s+(?P<src>\S+)\s+>\s+(?P<dst>\S+?):(?:\s+(?P<rest>.*)|$)$"
)
_FLAGS_RE = re.compile(r"\bFlags\s+\[(?P<flags>[^\]]+)\]")
_SEQ_RE = re.compile(r"\bseq\s+(?P<seq>\d+)(?::(?P<seq_end>\d+))?")
_WIN_RE = re.compile(r"\bwin\s+(?P<win>\d+)")
_LEN_RE = re.compile(r"\blength\s+(?P<length>\d+)")


@dataclass
class ParsedPacket:
    """Normalized packet metadata extracted from tcpdump verbose lines."""

    ts: float
    src_ip: str
    src_port: int
    dst_ip: str
    dst_port: int
    proto: str
    ip_len: int
    payload_len: int
    ttl: int
    tcp_flags: str = ""
    seq: Optional[int] = None
    win: int = 0
    ack: Optional[int] = None


def detect_default_interface() -> str:
    """Select a route-backed interface that exists in the current namespace."""
    available = {name for _, name in socket.if_nameindex()}
    commands = ([["route", "-n", "get", "default"], ["route", "-n", "get", "-inet6", "default"]]
                if sys.platform == "darwin" else
                [["ip", "-o", family, "route", "show", "default"] for family in ("-4", "-6")])
    for cmd in commands:
        try:
            output = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, text=True, timeout=2)
        except (OSError, subprocess.SubprocessError):
            continue
        for name in re.findall(r"(?:interface:|\bdev)\s+(\S+)", output):
            if name in available:
                return name
    raise ValueError("No default route. Specify --interface from: " + ", ".join(sorted(available)))


def parse_endpoint(token: str, proto: str) -> Tuple[str, int]:
    """Split a tcpdump endpoint token into (ip, port) for IPv4 or IPv6."""
    cleaned = token.strip().rstrip(":")
    if proto in ("tcp", "udp", "sctp") and "." in cleaned:
        host, maybe_port = cleaned.rsplit(".", 1)
        if maybe_port.isdigit():
            return host, int(maybe_port)
    return cleaned, 0


def _normalize_proto(proto_name: str, proto_num: str) -> str:
    """Map tcpdump protocol names/numbers to UNSW-NB15 protocol strings."""
    if proto_num in PROTO_NUM_MAP:
        return PROTO_NUM_MAP[proto_num]
    norm = proto_name.strip().lower()
    if norm in ("icmpv6", "ipv6-icmp"):
        return "icmp"
    return norm or "unas"


@dataclass
class _PendingIPv4Header:
    ts: float
    ttl: int
    proto: str
    ip_len: int


class TcpdumpParser:
    """Incremental line parser for `tcpdump -nn -tt -v` output."""

    def __init__(self) -> None:
        self._pending: Optional[_PendingIPv4Header] = None

    def _build_packet(
        self,
        ts: float,
        ttl: int,
        proto: str,
        ip_len: int,
        src_tok: str,
        dst_tok: str,
        rest: str,
    ) -> ParsedPacket:
        src_ip, src_port = parse_endpoint(src_tok, proto)
        dst_ip, dst_port = parse_endpoint(dst_tok, proto)

        flags = ""
        seq: Optional[int] = None
        win = 0
        payload_len = max(0, ip_len - 20)

        if proto == "tcp":
            f_m = _FLAGS_RE.search(rest)
            if f_m:
                flags = f_m.group("flags")
            s_m = _SEQ_RE.search(rest)
            if s_m:
                seq = int(s_m.group("seq"))
            w_m = _WIN_RE.search(rest)
            if w_m:
                win = int(w_m.group("win"))
            l_m = _LEN_RE.search(rest)
            if l_m:
                payload_len = int(l_m.group("length"))
            else:
                payload_len = max(0, ip_len - 40)
        elif proto == "udp":
            l_m = _LEN_RE.search(rest)
            if l_m:
                payload_len = int(l_m.group("length"))
            else:
                payload_len = max(0, ip_len - 28)

        return ParsedPacket(
            ts=ts,
            src_ip=src_ip,
            src_port=src_port,
            dst_ip=dst_ip,
            dst_port=dst_port,
            proto=proto,
            ip_len=ip_len,
            payload_len=payload_len,
            ttl=ttl,
            tcp_flags=flags,
            seq=seq,
            win=win,
        )

    def feed_line(self, line: str) -> Optional[ParsedPacket]:
        """Feed one stdout line from tcpdump; returns ParsedPacket when complete."""
        raw = line.rstrip("\r\n")
        if not raw:
            return None

        m6 = _IPV6_LINE_RE.match(raw)
        if m6:
            self._pending = None
            proto = _normalize_proto(m6.group("proto"), m6.group("pnum"))
            ip_len = 40 + int(m6.group("plen"))
            return self._build_packet(
                ts=float(m6.group("ts")),
                ttl=int(m6.group("ttl")),
                proto=proto,
                ip_len=ip_len,
                src_tok=m6.group("src"),
                dst_tok=m6.group("dst"),
                rest=m6.group("rest"),
            )

        m4 = _IPV4_HDR_RE.match(raw)
        if m4:
            self._pending = _PendingIPv4Header(
                ts=float(m4.group("ts")),
                ttl=int(m4.group("ttl")),
                proto=_normalize_proto(m4.group("proto"), m4.group("pnum")),
                ip_len=int(m4.group("length")),
            )
            return None

        if self._pending is not None:
            mf = _FLOW_LINE_RE.match(raw)
            if mf:
                hdr = self._pending
                self._pending = None
                return self._build_packet(
                    ts=hdr.ts,
                    ttl=hdr.ttl,
                    proto=hdr.proto,
                    ip_len=hdr.ip_len,
                    src_tok=mf.group("src"),
                    dst_tok=mf.group("dst"),
                    rest=mf.group("rest"),
                )
            # Unexpected non-indented line clears stale header
            if not raw[0].isspace():
                self._pending = None

        return None


@dataclass
class FlowAccumulator:
    first: ParsedPacket
    started: float
    touched: float
    first_ts: float
    last_ts: float
    packets: list = field(default_factory=lambda: [0, 0])
    sizes: list = field(default_factory=lambda: [0, 0])
    ttl: list = field(default_factory=lambda: [0, 0])
    fins: list = field(default_factory=lambda: [None, None])
    acks: list = field(default_factory=lambda: [None, None])

    def add(self, packet):
        side = int((packet.src_ip, packet.src_port) != (self.first.src_ip, self.first.src_port))
        self.packets[side] += 1
        self.sizes[side] += packet.ip_len
        if self.packets[side] == 1:
            self.ttl[side] = packet.ttl
        self.first_ts = min(self.first_ts, packet.ts)
        self.last_ts = max(self.last_ts, packet.ts)
        if packet.proto != "tcp":
            return False
        if "R" in packet.tcp_flags:
            return True
        if "F" in packet.tcp_flags and packet.seq is not None:
            self.fins[side] = (packet.seq + packet.payload_len + 1) % (2**32)
        if "." in packet.tcp_flags and packet.ack is not None:
            previous = self.acks[1-side]
            if previous is None or (packet.ack - previous) % (2**32) < 2**31:
                self.acks[1-side] = packet.ack
        return all(fin is not None and ack is not None and (ack-fin) % (2**32) < 2**31
                   for fin, ack in zip(self.fins, self.acks))

    def record(self):
        p = self.first
        return dict(id=str(uuid.uuid4()), timestamp=self.last_ts, src_ip=p.src_ip, dst_ip=p.dst_ip,
                    src_port=p.src_port, dst_port=p.dst_port, proto=p.proto,
                    dur=self.last_ts-self.first_ts, spkts=self.packets[0], dpkts=self.packets[1],
                    sbytes=self.sizes[0], dbytes=self.sizes[1], sttl=self.ttl[0], dttl=self.ttl[1])


class FlowTracker:
    def __init__(self, idle_timeout=2.5, active_timeout=10.0, capacity=10000):
        self.idle_timeout, self.active_timeout, self.capacity = idle_timeout, active_timeout, capacity
        self._active = {}
        self._closed = OrderedDict()

    def ingest(self, pkt, now=None):
        now = time.monotonic() if now is None else now
        key = (*sorted(((pkt.src_ip, pkt.src_port), (pkt.dst_ip, pkt.dst_port))), pkt.proto)
        while self._closed and next(iter(self._closed.values())) <= now:
            self._closed.popitem(last=False)
        if key in self._closed:
            if pkt.proto == "tcp" and "S" not in pkt.tcp_flags and pkt.payload_len == 0:
                return []
            self._closed.pop(key)
        ready = []
        acc = self._active.get(key)
        if acc and (now-acc.touched >= self.idle_timeout or now-acc.started >= self.active_timeout):
            ready.append(self._active.pop(key).record())
            acc = None
        if acc is None:
            if len(self._active) >= self.capacity:
                ready.append(self._active.pop(next(iter(self._active))).record())
            acc = FlowAccumulator(pkt, now, now, pkt.ts, pkt.ts)
            self._active[key] = acc
            logging.debug("flow_created protocol=%s", pkt.proto)
        acc.touched = now
        if acc.add(pkt):
            self._closed[key] = now + self.idle_timeout
            if len(self._closed) > self.capacity:
                self._closed.popitem(last=False)
            ready.append(self._active.pop(key).record())
        return ready

    def flush_expired(self, now_ts=None, flush_all=False):
        now = time.monotonic() if now_ts is None else now_ts
        return [self._active.pop(key).record() for key, acc in list(self._active.items())
                if flush_all or now-acc.touched >= self.idle_timeout or now-acc.started >= self.active_timeout]


def build_tcpdump_command(interface, pcap_path, bpf_filter):
    binary = "/usr/sbin/tcpdump" if os.path.exists("/usr/sbin/tcpdump") else "tcpdump"
    source = ["-r", pcap_path] if pcap_path else ["-p", "-i", interface]
    return [binary, *source, "-s", "160", "-U", "-w", "-", "--", bpf_filter or "ip or ip6"]


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Parse CLI options for live packet capture collector."""
    ap = argparse.ArgumentParser(
        description="Capture local packets via tcpdump and stream UNSW-NB15 flows to NetShield."
    )
    ap.add_argument("-i", "--interface", default=None, help="Network interface (auto-detected default e.g. en0)")
    ap.add_argument("--pcap", default=None, help="Optional .pcap file to replay without root privileges")
    ap.add_argument("--api-url", default="http://localhost:8000", help="NetShield FastAPI base URL")
    ap.add_argument("--model", default="capture_tree", help="Classifier model name (default: capture_tree)")
    ap.add_argument("--bpf", default=None, help="Optional tcpdump BPF filter (default: 'ip or ip6')")
    ap.add_argument("--idle-timeout", type=float, default=2.5, help="Idle flow timeout in seconds")
    ap.add_argument("--active-timeout", type=float, default=10.0, help="Max active flow duration in seconds")
    ap.add_argument("--flush-interval", type=float, default=2.0, help="Delivery queue polling interval in seconds")
    ap.add_argument("--batch-size", type=int, default=25, help="Max records fetched per delivery cycle")
    ap.add_argument("--dry-run", action="store_true", help="Print extracted flows without calling backend API")
    ap.add_argument("--verbose", action="store_true", help="Enable per-packet metadata event logs")
    ap.add_argument("--parent-pid", type=int, help=argparse.SUPPRESS)
    ap.add_argument("--status-file")
    ap.add_argument("--max-retries", type=int, default=12)
    return ap.parse_args(argv)


if __name__ == "__main__":
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from collector.runtime import run_capture
    try:
        sys.exit(run_capture(parse_args()))
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
