"""Persist captured measurements before independent HTTP delivery."""
import json
import logging
import random
import sqlite3
import threading
import time
import urllib.request
import urllib.error


class Spool:
    def __init__(self, path, api, token, max_retries, capacity=100000, window=25, interval=.2):
        self.db = sqlite3.connect(path, timeout=10)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("CREATE TABLE IF NOT EXISTS queue(id TEXT PRIMARY KEY, payload TEXT, attempts INTEGER DEFAULT 0, due REAL DEFAULT 0, dead INTEGER DEFAULT 0)")
        self.db.execute("CREATE TABLE IF NOT EXISTS metrics(name TEXT PRIMARY KEY, total INTEGER NOT NULL)")
        self.db.commit()
        self.path, self.api, self.token = path, api, token
        self.max_retries, self.capacity = max_retries, capacity
        self.stop = threading.Event()
        self.window, self.interval = window, interval
        self.worker = threading.Thread(target=self.deliver, daemon=True)
        self.worker.start()

    def add(self, flow):
        with self.db:
            if self.db.execute("SELECT count(*) FROM queue").fetchone()[0] >= self.capacity:
                logging.error("queue_overflow flow=%s", flow["id"])
                return False
            self.db.execute("INSERT INTO queue(id,payload) VALUES (?,?)", (flow["id"], json.dumps(flow)))
        return True

    def counts(self):
        pending, dead = self.db.execute("SELECT count(CASE WHEN dead=0 THEN 1 END),sum(dead) FROM queue").fetchone()
        return {"pending": pending, "dead_letters": dead or 0,
                **dict(self.db.execute("SELECT name,total FROM metrics"))}

    def deliver(self):
        db = sqlite3.connect(self.path, timeout=10)
        try:
            while not self.stop.is_set():
                rows = db.execute("SELECT id,payload,attempts FROM queue WHERE dead=0 AND due<=? ORDER BY rowid LIMIT ?",
                                  (time.time(), self.window)).fetchall()
                if not rows:
                    self.stop.wait(self.interval)
                    continue
                for row in rows:
                    if self.stop.is_set():
                        break
                    key, payload, attempts = row
                    req = urllib.request.Request(self.api.rstrip("/") + "/api/v1/capture/flows",
                                                 payload.encode(), headers={"Content-Type": "application/json",
                                                 "Authorization": "Bearer " + self.token})
                    try:
                        logging.debug("prediction_submitted flow=%s", key)
                        with urllib.request.urlopen(req, timeout=3) as response:
                            if json.load(response)["prediction"] not in (0, 1):
                                raise ValueError("Invalid prediction receipt")
                    except (OSError, ValueError, KeyError) as exc:
                        attempts += 1
                        permanent = isinstance(exc, urllib.error.HTTPError) and exc.code in (400, 409, 422)
                        dead = permanent or attempts >= self.max_retries
                        delay = random.uniform(0.5, 1) * min(300, 2 ** min(attempts, 9))
                        with db:
                            db.execute("INSERT INTO metrics VALUES ('failed_submissions',1) ON CONFLICT(name) DO UPDATE SET total=total+1")
                            db.execute("UPDATE queue SET attempts=?, due=?, dead=? WHERE id=?",
                                       (attempts, time.time()+delay, int(dead), key))
                        logging.warning("delivery_failure flow=%s attempt=%s dead=%s", key, attempts, dead)
                    else:
                        logging.debug("prediction_received flow=%s", key)
                        with db:
                            db.execute("INSERT INTO metrics VALUES ('submitted',1) ON CONFLICT(name) DO UPDATE SET total=total+1")
                            db.execute("DELETE FROM queue WHERE id=?", (key,))
        finally:
            db.close()

    def close(self):
        self.stop.set()
        self.worker.join()
        self.db.close()
