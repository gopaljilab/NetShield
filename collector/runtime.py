"""Host-side tcpdump lifecycle, metadata decoding and delivery."""
from collections import Counter
from contextlib import ExitStack
import fcntl
import hashlib
import sys
import ipaddress
import json
import logging
import os
from pathlib import Path
import re
from urllib.parse import urlsplit
import selectors
import signal
import socket
import subprocess
import time

from collector.live_capture import FlowTracker, ParsedPacket, build_tcpdump_command, detect_default_interface
from collector.pcap import Stream, decode
from collector.spool import Spool


def interface_addresses(interface):
    if not interface:
        return set()
    cmd = (["ifconfig", interface] if sys.platform == "darwin" else
           ["ip", "-o", "addr", "show", "dev", interface])
    try:
        output = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL, timeout=3)
    except (OSError, subprocess.SubprocessError):
        return set()
    addresses = set()
    for raw in re.findall(r"\binet6?\s+([^\s/%]+)", output):
        try:
            addresses.add(str(ipaddress.ip_address(raw)))
        except ValueError:
            continue
    return addresses


class CaptureLog(logging.Formatter):
    def format(self, record):
        return json.dumps({"timestamp": record.created, "level": record.levelname,
                           "event": record.getMessage().split(" ",1)[0],
                           "message": record.getMessage()})


def run_capture(args):
    handler = logging.StreamHandler()
    handler.setFormatter(CaptureLog())
    logging.basicConfig(handlers=[handler], level=logging.DEBUG if args.verbose else logging.INFO)
    iface = None if args.pcap else args.interface or detect_default_interface()
    if iface and iface not in {name for _, name in socket.if_nameindex()}:
        raise ValueError("Unknown interface. Specify --interface from: " +
                         ", ".join(name for _, name in socket.if_nameindex()))
    if args.model not in ("capture_tree", None):
        raise ValueError("Live measurements require --model capture_tree")
    if min(args.idle_timeout, args.active_timeout, args.max_retries, args.batch_size, args.flush_interval) <= 0:
        raise ValueError("Timeouts and retry count must be positive")
    token = os.environ.get("NETSHIELD_CAPTURE_TOKEN", "")
    if not args.dry_run and not token:
        raise ValueError("Set NETSHIELD_CAPTURE_TOKEN to the backend operator token.")
    directory = Path(os.environ.get("NETSHIELD_STATE_DIR", Path.home()/".netshield"))
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    identity = hashlib.sha256(str(iface or Path(args.pcap).resolve()).encode()).hexdigest()[:24]
    tracker = FlowTracker(args.idle_timeout, args.active_timeout)
    stream = Stream()
    stats = dict(state="starting", interface=iface, packets=0, parsed=0, ignored=0, dropped=None,
                 flows=0, queue_overflow=0, bytes=0, protocols=Counter())
    addresses = interface_addresses(iface)
    if addresses:
        stats.update(incoming_bytes=0, outgoing_bytes=0)
    last_update = 0
    replay_clock = 0
    stderr_tail = ""
    stopping = False

    with ExitStack() as stack:
        lock = stack.enter_context(open(directory / (identity+".lock"), "a"))
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("A collector already owns this interface or replay file.")
        spool = None
        if not args.dry_run:
            spool = Spool(directory/(identity+".sqlite"), args.api_url, token, args.max_retries,
                          window=args.batch_size, interval=args.flush_interval)
            stack.callback(spool.close)

        def publish():
            if args.status_file:
                path = Path(args.status_file)
                temp = path.with_suffix(".tmp")
                temp.write_text(json.dumps(dict(stats, **(spool.counts() if spool else {}))))
                temp.replace(path)

        def finalized(flows):
            for flow in flows:
                stats["flows"] += 1
                logging.debug("flow_finalized id=%s", flow["id"])
                flow["source"] = "pcap" if args.pcap else "live_capture"
                if spool:
                    if not spool.add(flow):
                        stats["queue_overflow"] += 1
                else:
                    print(f"[DRY-RUN] {flow['proto']} pkts={flow['spkts']}/{flow['dpkts']}")

        capture_filter = args.bpf or "ip or ip6"
        if not args.pcap and not args.dry_run:
            target = urlsplit(args.api_url)
            if target.scheme not in ("https", "http") or not target.hostname:
                raise ValueError("Invalid prediction API URL")
            port = target.port or (443 if target.scheme == "https" else 80)
            hosts = {ipaddress.ip_address(info[4][0]) for info in socket.getaddrinfo(target.hostname, port)}
            exclusions = " or ".join(f"host {ip}" for ip in hosts)
            capture_filter = f"({capture_filter}) and not (tcp port {port} and ({exclusions}))"
        cmd = build_tcpdump_command(iface, args.pcap, capture_filter)
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        def interrupt(*_):
            nonlocal stopping
            stopping = True
            if proc.poll() is None:
                proc.terminate()
        for sig in (signal.SIGTERM, signal.SIGINT):
            stack.callback(signal.signal, sig, signal.signal(sig, interrupt))
        selector = stack.enter_context(selectors.DefaultSelector())
        for pipe in (proc.stdout, proc.stderr):
            stack.callback(pipe.close)
            selector.register(pipe, selectors.EVENT_READ)
        logging.info("capture_start interface=%s replay=%s", iface, bool(args.pcap))
        try:
            while selector.get_map():
                if args.parent_pid and os.getppid() != args.parent_pid:
                    interrupt()
                for key, _ in selector.select(.25):
                    chunk = os.read(key.fd, 65536)
                    if not chunk:
                        selector.unregister(key.fileobj)
                    elif key.fileobj is proc.stderr:
                        stderr_tail = (stderr_tail + chunk.decode(errors="replace"))[-2048:]
                        if "listening on " in stderr_tail:
                            stats["state"] = "running"
                        drops = re.search(r"(\d+) packets dropped by kernel", stderr_tail)
                        if drops:
                            stats["dropped"] = int(drops[1])
                    else:
                        for ts, raw in stream.feed(chunk):
                            logging.debug("packet_received timestamp=%s", ts)
                            stats["packets"] += 1
                            pkt = decode(raw, stream.link, ts, ParsedPacket)
                            if pkt is None:
                                stats["ignored"] += 1
                                logging.debug("packet_ignored timestamp=%s", ts)
                                continue
                            stats["state"] = "running"
                            stats["parsed"] += 1
                            stats["bytes"] += pkt.ip_len
                            stats["protocols"][pkt.proto] += 1
                            if pkt.src_ip in addresses:
                                stats["outgoing_bytes"] += pkt.ip_len
                            if pkt.dst_ip in addresses:
                                stats["incoming_bytes"] += pkt.ip_len
                            replay_clock = max(ts, replay_clock)
                            finalized(tracker.ingest(pkt, replay_clock if args.pcap else None))
                now = time.monotonic()
                if now-last_update >= .5:
                    finalized(tracker.flush_expired(replay_clock if args.pcap else now))
                    publish()
                    last_update = now
            if stream.buffer and not stopping:
                raise ValueError("Incomplete PCAP record")
        finally:
            if proc.poll() is None and (stopping or selector.get_map()):
                proc.terminate()
            try:
                rc = proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
                rc = proc.wait()
            finalized(tracker.flush_expired(flush_all=True))
            stats["state"] = "stopped" if stopping or rc == 0 else "error"
            if stats["state"] == "error":
                stats["error"] = stderr_tail.strip()
            if args.pcap and spool:
                deadline = time.monotonic()+5
                while spool.counts()["pending"] and time.monotonic()<deadline:
                    time.sleep(.05)
            publish()
            logging.info("capture_stop %s", json.dumps(stats))
        return 0 if stopping else rc
