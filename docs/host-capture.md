# Host capture

Run the following from the repository root. Use a single host backend worker. The capture panel sends its operator token only to the dashboard’s same-origin API proxy. Use loopback for local operation and an authorized interface. The backend runs as the logged-in user. Only the tcpdump helper needs permission to read the capture device.

## macOS development

Use Python 3.9–3.11 and Node 20 or 22. macOS normally ships tcpdump. If capture reports BPF permission denied, have the administrator configure the Wireshark ChmodBPF component for the capture operator and start a new login session. Avoid starting the API with sudo.


```bash
cd /Users/gopalguptamac/Downloads/NetSheild
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
route -n get default
ifconfig -l
/usr/sbin/tcpdump --version
export NETSHIELD_CAPTURE_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
printf %s "$NETSHIELD_CAPTURE_TOKEN" | pbcopy
export NETSHIELD_HOST_CONTROL=1
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

In another terminal:

```bash
cd /Users/gopalguptamac/Downloads/NetSheild/frontend
npm ci
npm run dev -- --host 127.0.0.1
```

Open http://127.0.0.1:3001, select Traffic Monitor, paste the token, choose the authorized interface and start capture. Wait for running status, generate ordinary traffic on that interface and wait for idle flow expiration. Compare packet counters with generated flows and acknowledged predictions. Use Stop capture to flush partial flows. An unavailable drop count displays a dash. The feed reports model output and estimated attack probability. Directional rates use the interface’s local addresses at startup. Bridge traffic can have neither endpoint local.

## Linux and Docker

On Debian/Ubuntu install the host prerequisites with `sudo apt-get install tcpdump iproute2 python3-venv`. Inspect `ip route show default` and `ip link show`. The administrator must supply capture access for the operator using a restricted capture helper with the required network capture capability. Never grant capabilities to Python or run FastAPI as root. Continue with the venv and uvicorn commands above from the Linux checkout. Copy the token locally instead of using pbcopy.

For Docker, export the token in the Compose shell and run `docker compose up --build`. Run the collector on the host with the same token and API address. Docker Desktop’s interfaces belong to its VM. Browser start/stop controls require the host backend. Production Compose stores acknowledged records in the capture-history volume. Use `docker compose logs backend frontend` for service logs. The default model for manual records is set by NETSHIELD_DEFAULT_MODEL. Capture uses capture_tree exclusively.

## Replay and verification

```bash
python -m collector.live_capture --pcap /absolute/path/to/capture.pcap --dry-run
python -m collector.live_capture --pcap /absolute/path/to/capture.pcap --api-url http://127.0.0.1:8000
python -m collector.live_capture --interface lo0 --dry-run
python -m pytest -q
NETSHIELD_LIVE_SMOKE=1 python -m pytest -q tests/test_capture_control.py -k live_loopback
```

To verify the full replay path through a temporary HTTP server and Chrome, build the frontend and run `NETSHIELD_BROWSER_E2E=1 python -m pytest -q tests/test_live_capture.py -k replay_reaches_full_dashboard`. The browser test uses Node 22 and a local Chrome installation. Set CHROME_BIN if Chrome is outside the default location.

The opt-in check generates local UDP traffic and requires BPF access. Offline replay needs no capture privilege. For submission, export the same operator token as the backend. Select PCAP replay predictions in Traffic Monitor to inspect replay records.

## Capture and delivery contract

tcpdump emits a bounded snapshot stream to the host process. The decoder consumes packet headers and releases the bytes. It supports Ethernet/VLAN, loopback, raw IP and Linux cooked link types. Fragment reassembly, tunnels and arbitrary IPv6 extensions are outside this decoder. TCP FIN requires acknowledgment of both directional FIN sequence numbers. RST closes immediately. Idle and active expiration use monotonic time for live capture and packet time for replay. The tracker limits active flows to 10,000.

Each finalized record enters an on-disk SQLite queue before a worker submits it. The API commits the prediction and stable flow ID together before acknowledging it. Reopening the same interface or replay file resumes its outstanding queue. A deliberate second replay generates new flow IDs. Retry exhaustion or a permanent validation conflict retains the record in the dead-letter queue. Each queue holds at most 100,000 records including dead letters. Overflow is counted. An unexpected collector termination can lose active flows that have not been finalized.

NETSHIELD_STATE_DIR sets the state directory (default ~/.netshield). NETSHIELD_CAPTURE_API sets the host supervisor’s prediction API address (default http://127.0.0.1:8000). Keep the operator token and local database private. The SQLite history contains endpoint addresses. Historical capture records have no automatic deletion schedule. Separate workers or replicas cannot share the in-process host supervisor.

## Model evidence

The five original estimators and their fitted preprocessor are preserved. backend/requirements.txt pins the verified local ML runtime. The historical training environment of the original artifacts is incompletely recorded. The new decision tree uses the seven numeric columns in ml/train_capture.py in a fixed order, without scaling, imputation or categorical encoding. Rebuild with python -m ml.train_capture. The named training split has 82,332 records and the evaluation split has 175,341. Dataset accuracy was 90.38% and attack recall was 87.81%. These figures evaluate CSV data. Independent labeled live validation is outstanding.
