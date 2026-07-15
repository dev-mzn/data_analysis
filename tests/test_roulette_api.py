import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from roulette_api.server import LIVE_SESSIONS, RouletteApiHandler
from roulette_api.service import build_live_session, build_prediction_response


SAMPLE_OUTCOMES = ([0, 32, 15, 19, 4, 21, 2, 25, 17, 34] * 6) + [6, 27, 13, 36, 11]


def test_prediction_response_returns_top_five_candidates():
    response = build_prediction_response({"recent_outcomes": SAMPLE_OUTCOMES})

    assert response["mode"] == "historical_state_candidate_ranking"
    assert len(response["top_5_possible_numbers"]) == 5
    assert len(response["candidates"]) == 5
    assert all(0 <= number <= 36 for number in response["top_5_possible_numbers"])
    assert response["ml_stage_ready"]["random_forest"] is True
    assert "does not guarantee future outcomes" in response["safety_note"]


def test_prediction_response_accepts_text_input_and_top_n():
    response = build_prediction_response({"recent_outcomes": ",".join(map(str, SAMPLE_OUTCOMES)), "top_n": 8})

    assert len(response["candidates"]) == 8
    assert response["top_5_possible_numbers"] == [item["number"] for item in response["candidates"][:5]]


def test_prediction_response_rejects_invalid_payload():
    with pytest.raises(ValueError):
        build_prediction_response({"recent_outcomes": [1, 2, 99]})


def test_live_session_checks_previous_prediction_then_predicts_next():
    session = build_live_session(
        {
            "historical_records": SAMPLE_OUTCOMES,
            "recent_outcomes": [6, 27, 13, 36, 11],
        }
    )
    start = session.start_response()
    actual = start["next_top_5_possible_numbers"][0]

    next_response = session.record_spin(actual)

    assert next_response["result_for_new_spin"]["outcome"] == "win"
    assert next_response["result_for_new_spin"]["actual_number"] == actual
    assert len(next_response["next_top_5_possible_numbers"]) == 5
    assert next_response["session_score"]["wins"] == 1


def test_http_predict_endpoint_returns_json():
    server = ThreadingHTTPServer(("127.0.0.1", 0), RouletteApiHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/predict"
        request = urllib.request.Request(
            url,
            data=json.dumps({"recent_outcomes": SAMPLE_OUTCOMES}).encode("utf-8"),
            headers={"content-type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=10) as response:
            payload = json.loads(response.read().decode("utf-8"))
    finally:
        server.shutdown()
        thread.join(timeout=5)

    assert payload["app"] == "roulette-historical-state-api"
    assert len(payload["top_5_possible_numbers"]) == 5


def test_http_live_session_accepts_single_new_spin():
    LIVE_SESSIONS.clear()
    server = ThreadingHTTPServer(("127.0.0.1", 0), RouletteApiHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base_url = f"http://127.0.0.1:{server.server_port}"
        start_request = urllib.request.Request(
            f"{base_url}/live/start",
            data=json.dumps(
                {
                    "session_id": "table-a",
                    "historical_records": SAMPLE_OUTCOMES,
                    "recent_outcomes": [6, 27, 13, 36, 11],
                }
            ).encode("utf-8"),
            headers={"content-type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(start_request, timeout=10) as response:
            started = json.loads(response.read().decode("utf-8"))
        spin_request = urllib.request.Request(
            f"{base_url}/live/spin",
            data=json.dumps({"session_id": "table-a", "number": started["next_top_5_possible_numbers"][0]}).encode("utf-8"),
            headers={"content-type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(spin_request, timeout=10) as response:
            spin = json.loads(response.read().decode("utf-8"))
    finally:
        server.shutdown()
        thread.join(timeout=5)
        LIVE_SESSIONS.clear()

    assert started["mode"] == "live_session_started"
    assert spin["result_for_new_spin"]["outcome"] == "win"
    assert len(spin["next_top_5_possible_numbers"]) == 5


def test_http_predict_endpoint_reports_bad_request():
    server = ThreadingHTTPServer(("127.0.0.1", 0), RouletteApiHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/predict"
        request = urllib.request.Request(
            url,
            data=json.dumps({"recent_outcomes": [1, 2, 99]}).encode("utf-8"),
            headers={"content-type": "application/json"},
            method="POST",
        )
        with pytest.raises(urllib.error.HTTPError) as excinfo:
            urllib.request.urlopen(request, timeout=10)
    finally:
        server.shutdown()
        thread.join(timeout=5)

    assert excinfo.value.code == 400
