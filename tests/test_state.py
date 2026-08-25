from manju.state import StateStore
from manju.agnes import video_result_url


def test_state_round_trip(tmp_path):
    store = StateStore(tmp_path / "state.sqlite3")
    try:
        store.upsert(
            "abc",
            "image",
            "completed",
            payload={"prompt": "x"},
            result={"local_path": "x.png"},
        )
        record = store.get("abc")
        assert record is not None
        assert record["status"] == "completed"
        assert record["payload"]["prompt"] == "x"
        assert record["result"]["local_path"] == "x.png"
    finally:
        store.close()


def test_video_result_url_supports_current_and_documented_shapes():
    assert video_result_url({"url": "https://example.com/current.mp4"}) == (
        "https://example.com/current.mp4"
    )
    assert video_result_url(
        {"metadata": {"url": "https://example.com/documented.mp4"}}
    ) == "https://example.com/documented.mp4"
