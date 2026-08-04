from app import database


def test_record_event_includes_model_version(monkeypatch):
    captured = {}

    def fake_insert_one(document):
        captured.update(document)

    monkeypatch.setattr(database._collection, "insert_one", fake_insert_one)
    database.record_event("C-TEST", 1000.0, 0.42, "MEDIUM")

    assert captured["modelVersion"] == database.MODEL_VERSION
    assert captured["customerId"] == "C-TEST"
    assert captured["riskLevel"] == "MEDIUM"
    assert "createdAt" in captured
