from app import db, seed

def test_seed_is_idempotent():
    seed.reset(); seed.load_if_empty(); seed.load_if_empty()
    assert len(db.list_villages())==12
    assert len(db.list_animals())==8

def test_history_and_temporary_id_exist():
    assert db.get_animal('TMP-0008')['id_type']=='temporary'
    assert len(db.list_events('TAG001'))>=1


def test_real_mode_loads_official_villages_without_fake_clinics():
    from pathlib import Path

    seed.reset(mode="real")
    villages = db.list_villages()

    assert len(villages) == 40
    assert all(v["simulated"] == 0 for v in villages)
    assert all(v["source_id"] == "census2019_karnataka_village" for v in villages)
    assert all(v["data_origin"] == "real_official" for v in villages)
    assert all(v["coord_quality"] == "missing" for v in villages)
    assert len(db.list_animals()) == 8

    with db.connect() as connection:
        assert connection.execute("SELECT COUNT(*) FROM clinics").fetchone()[0] == 0

    # Restore the default demo database for the rest of the test session.
    seed.reset(mode="demo")
    assert len(db.list_villages()) == 12
