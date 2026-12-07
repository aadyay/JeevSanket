"""Deterministic demo and provenance-aware real-village seed data."""
import csv
import json
import os
from pathlib import Path

from .passwords import hash_password
from . import db
from . import config


def _hash(password):
    return hash_password(password)


def data_mode():
    return config.get_data_mode()


def _load_real_villages():
    csv_path = Path(__file__).resolve().parent.parent / "data" / "clean" / "villages_real.csv"
    if not csv_path.is_file():
        raise RuntimeError(f"Real-data mode requires {csv_path}; refusing demo fallback.")

    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))

    if not rows:
        raise RuntimeError("Real-data mode requires village records; villages_real.csv is empty.")

    required = {"village_id", "village_name", "cattle", "buffalo", "source_id", "data_origin"}
    if not required.issubset(rows[0]):
        raise RuntimeError("villages_real.csv is missing required provenance/population columns.")

    for row in rows:
        if not row.get("village_id") or not row.get("village_name"):
            raise RuntimeError("Real village row is missing its ID or name.")
    return rows


def reset(mode=None):
    mode = (mode or data_mode()).strip().lower()
    if mode not in ("demo", "real"):
        raise ValueError("Data mode must be 'demo' or 'real'.")

    db.init()
    real_rows = _load_real_villages() if mode == "real" else []

    with db.connect() as c:
        for table in ("alerts", "reminders", "payouts", "notifications", "events",
                      "cases", "animals", "paravets", "clinics", "vaccine_schedule",
                      "users", "villages"):
            c.execute(f"DELETE FROM {table}")

        villages = []
        if mode == "demo":
            for i in range(12):
                vid = f"V{i+1:02d}"
                villages.append(vid)
                c.execute(
                    """INSERT INTO villages
                    (village_id,name,lat,lon,simulated,data_origin)
                    VALUES(?,?,?,?,1,'simulated_demo')""",
                    (vid, f"Simulated Village {i+1}",
                     15.20 + (i // 4) * 0.04, 75.70 + (i % 4) * 0.035)
                )
        else:
            for row in real_rows:
                vid = row["village_id"].strip()
                villages.append(vid)
                c.execute(
                    """INSERT INTO villages
                    (village_id,name,lat,lon,simulated,source_id,data_origin,
                     coord_quality,cattle,buffalo,taluk,district,state)
                    VALUES(?,?,?,?,0,?,?,?,?,?,?,?,?)""",
                    (
                        vid, row["village_name"].strip(),
                        float(row["lat"]) if row.get("lat", "").strip() else None,
                        float(row["lon"]) if row.get("lon", "").strip() else None,
                        row.get("source_id"), row.get("data_origin"),
                        row.get("coord_quality"),
                        int(row["cattle"]) if row.get("cattle", "").strip() else None,
                        int(row["buffalo"]) if row.get("buffalo", "").strip() else None,
                        row.get("taluk"), row.get("district"), row.get("state")
                    )
                )

        # All people, animals, cases and paravets below are synthetic demo accounts.
        farmer_villages = [villages[min(i, len(villages)-1)] for i in (0, 1, 4, 7, 9)]
        roles = [
            ("U-F01", "farmer", "Demo Farmer 1", "9000000001", farmer_villages[0]),
            ("U-F02", "farmer", "Demo Farmer 2", "9000000002", farmer_villages[1]),
            ("U-F03", "farmer", "Demo Farmer 3", "9000000003", farmer_villages[2]),
            ("U-F04", "farmer", "Demo Farmer 4", "9000000004", farmer_villages[3]),
            ("U-F05", "farmer", "Demo Farmer 5", "9000000005", farmer_villages[4]),
        ]
        for i in range(3):
            assigned = villages[i * len(villages) // 3:(i + 1) * len(villages) // 3]
            roles.append((f"U-P{i+1:02}", "paravet", f"Demo Paravet {i+1}",
                          f"910000000{i+1}", assigned[0]))
        roles.append(("U-UNION", "union", "Demo Union Officer", "9200000001", villages[0]))

        for uid, role, name, phone, vid in roles:
            c.execute(
                "INSERT INTO users VALUES(?,?,?,?,?,?,?)",
                (uid, uid.lower(), role, name, phone, _hash("demo123"), vid)
            )

        for i in range(3):
            assigned = villages[i * len(villages) // 3:(i + 1) * len(villages) // 3]
            c.execute("INSERT INTO paravets VALUES(?,?)",
                      (f"U-P{i+1:02}", json.dumps(assigned)))

        animals = [
            ("TAG001", "tag", "Gauri", "cow", "U-F01", farmer_villages[0]),
            ("TAG002", "tag", "Lakshmi", "buffalo", "U-F01", farmer_villages[0]),
            ("TAG003", "tag", "Nandi", "cow", "U-F02", farmer_villages[1]),
            ("TAG004", "tag", "Kamala", "buffalo", "U-F03", farmer_villages[2]),
            ("TAG005", "tag", "Rani", "cow", "U-F03", farmer_villages[2]),
            ("TAG006", "tag", "Moti", "cow", "U-F04", farmer_villages[3]),
            ("TAG007", "tag", "Chinni", "cow", "U-F05", farmer_villages[4]),
            ("TMP-0008", "temporary", "Young calf", "cow", "U-F02", farmer_villages[1]),
        ]
        for aid, itype, nick, species, owner, vid in animals:
            c.execute("INSERT INTO animals VALUES(?,?,?,?,?,?,?)",
                      (aid, itype, nick, species, owner, vid, db.now()))

        if mode == "demo":
            c.execute("INSERT INTO clinics VALUES(?,?,?,?,?)",
                      ("CL-01", "District Veterinary Clinic", villages[0],
                       "clinic", "Simulated clinic for prototype"))
            c.execute("INSERT INTO clinics VALUES(?,?,?,?,?)",
                      ("CL-1962", "1962 Mobile Unit", villages[0],
                       "mobile_unit", "Simulated service; not a live connection"))

        # The real institution CSV is currently empty. Never invent clinics.
        c.execute("INSERT INTO vaccine_schedule VALUES(?,?,?,?,?)",
                  ("VS-01", "cow", 90, "Demo vaccine",
                   "placeholder until the DAHD schedule is verified"))

        samples = [
            ("C-001", "TAG001", ["not_eating", "milk_drop_or_blood"], ["recently_calved"], "amber", 1),
            ("C-002", "TAG002", ["mild_limp"], [], "green", 0),
            ("C-003", "TAG003", ["high_fever"], [], "amber", 1),
            ("C-004", "TAG004", ["cannot_stand"], ["getting_worse"], "red", 1),
            ("C-005", "TAG006", ["mild_cough"], [], "green", 0),
            ("C-006", "TMP-0008", ["watery_diarrhoea"], ["young_calf"], "amber", 1),
        ]
        for cid, aid, symptoms, modifiers, level, urgent in samples:
            animal = next(x for x in animals if x[0] == aid)
            vid = animal[5]
            c.execute(
                "INSERT INTO cases VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (cid, aid, vid, json.dumps(symptoms), json.dumps(modifiers),
                 0.9, 1, level, urgent, json.dumps(["Synthetic demo case"]),
                 f"{level.title()} case recorded. This is guidance, not a diagnosis.",
                 "closed", "Synthetic demo report", db.now())
            )
            c.execute(
                "INSERT INTO events VALUES(?,?,?,?,?,?,?)",
                (f"EV-{cid}", aid, cid, "case", "Synthetic demo case", None, db.now())
            )
    return True


def load_if_empty():
    db.init()
    with db.connect() as c:
        count = c.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if count == 0:
        reset()
