"""Small standard-library HTTP API for roulette candidate ranking."""

from __future__ import annotations

import argparse
import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock
from typing import Any

from .service import DEFAULT_SESSION_ID, LivePredictionSession, build_live_session, build_prediction_response


LIVE_SESSIONS: dict[str, LivePredictionSession] = {}
LIVE_SESSIONS_LOCK = Lock()


class RouletteApiHandler(BaseHTTPRequestHandler):
    server_version = "RouletteHistoricalStateAPI/0.1"

    def do_GET(self) -> None:
        if self.path.rstrip("/") == "/health":
            self._send_json({"status": "ok", "app": "roulette-historical-state-api"})
            return
        self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        route = self.path.rstrip("/")
        if route not in {"/predict", "/live/start", "/live/spin"}:
            self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)
            return
        try:
            payload = self._read_json()
            if route == "/predict":
                response = build_prediction_response(payload)
            elif route == "/live/start":
                response = self._start_live_session(payload)
            else:
                response = self._record_live_spin(payload)
        except ValueError as exc:
            self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return
        except json.JSONDecodeError:
            self._send_json({"error": "Request body must be valid JSON."}, status=HTTPStatus.BAD_REQUEST)
            return
        self._send_json(response)

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("content-length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        payload = json.loads(body or "{}")
        if not isinstance(payload, dict):
            raise ValueError("Request JSON must be an object.")
        return payload

    def _send_json(self, payload: dict[str, Any], *, status: HTTPStatus = HTTPStatus.OK) -> None:
        data = json.dumps(payload, default=str).encode("utf-8")
        self.send_response(int(status))
        self.send_header("content-type", "application/json; charset=utf-8")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _start_live_session(self, payload: dict[str, Any]) -> dict[str, Any]:
        session_id = str(payload.get("session_id", DEFAULT_SESSION_ID))
        session = build_live_session(payload)
        response = session.start_response()
        response["session_id"] = session_id
        with LIVE_SESSIONS_LOCK:
            LIVE_SESSIONS[session_id] = session
        return response

    def _record_live_spin(self, payload: dict[str, Any]) -> dict[str, Any]:
        session_id = str(payload.get("session_id", DEFAULT_SESSION_ID))
        if "number" not in payload:
            raise ValueError("Spin request must include number.")
        with LIVE_SESSIONS_LOCK:
            session = LIVE_SESSIONS.get(session_id)
        if session is None:
            raise ValueError(f"No live session found for session_id={session_id!r}. Call /live/start first.")
        response = session.record_spin(int(payload["number"]))
        response["session_id"] = session_id
        return response


def run(host: str = "127.0.0.1", port: int = 8088) -> None:
    server = ThreadingHTTPServer((host, port), RouletteApiHandler)
    print(f"Roulette historical-state API listening on http://{host}:{port}")
    print("POST /predict with {'recent_outcomes': [17, 34, 6, ...]}")
    print("POST /live/start once, then POST /live/spin with only the newest number")
    server.serve_forever()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the roulette historical-state API app.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8088)
    args = parser.parse_args()
    run(args.host, args.port)


if __name__ == "__main__":
    main()
