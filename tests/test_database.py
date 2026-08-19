from backend import database


def test_database_seed_and_status_update(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.init_db()
    reports = database.list_reports()
    assert len(reports) == 3
    updated = database.update_status("DEMO-A1", "Repaired")
    assert updated["status"] == "Repaired"
    stats = database.get_stats()
    assert stats["total"] == 3
