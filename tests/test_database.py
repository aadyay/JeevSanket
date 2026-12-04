from app import db, seed

def test_seed_is_idempotent():
    seed.reset(); seed.load_if_empty(); seed.load_if_empty()
    assert len(db.list_villages())==12
    assert len(db.list_animals())==8

def test_history_and_temporary_id_exist():
    assert db.get_animal('TMP-0008')['id_type']=='temporary'
    assert len(db.list_events('TAG001'))>=1
