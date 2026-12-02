from datetime import date, timedelta

from fastapi.testclient import TestClient

from app.cycles.models import CycleEntry
from app.cycles.schemas import Phase
from app.cycles.service import infer_phase
from app.users.models import User

_NONEXISTENT_UUID = "00000000-0000-0000-0000-000000000000"


def _login(client: TestClient, email: str = "test@example.com", password: str = "testpass") -> None:
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "last_period_start": "2024-01-01"},
    )
    client.post("/api/v1/auth/login", data={"username": email, "password": password})


# --- Auth ---


def test_register_new_user(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "new@example.com", "password": "pw", "last_period_start": "2024-01-01"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "new@example.com"
    assert "id" in data
    assert "created_at" in data
    assert "hashed_password" not in data
    assert "password" not in data


def test_register_duplicate_email(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "dup@example.com", "password": "pw", "last_period_start": "2024-01-01"},
    )
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "dup@example.com", "password": "other", "last_period_start": "2024-01-01"},
    )
    assert resp.status_code == 400


def test_login_correct_credentials(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "user@example.com", "password": "secret", "last_period_start": "2024-01-01"},
    )
    resp = client.post("/api/v1/auth/login", data={"username": "user@example.com", "password": "secret"})
    assert resp.status_code == 200
    assert "access_token" in resp.cookies


def test_login_wrong_password(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "user@example.com", "password": "secret", "last_period_start": "2024-01-01"},
    )
    resp = client.post("/api/v1/auth/login", data={"username": "user@example.com", "password": "wrong"})
    assert resp.status_code == 401


def test_login_unknown_email(client):
    resp = client.post("/api/v1/auth/login", data={"username": "nobody@example.com", "password": "pw"})
    assert resp.status_code == 401


def test_refresh_token(client):
    _login(client)
    resp = client.post("/api/v1/auth/refresh")
    assert resp.status_code == 200
    assert resp.json() == {"ok": True}
    assert "access_token" in resp.cookies


def test_logout(client):
    _login(client)
    resp = client.post("/api/v1/auth/logout")
    assert resp.status_code == 200
    resp = client.get("/api/v1/cycles/")
    assert resp.status_code == 401


# --- Cycles ---


def test_create_cycle(client):
    _login(client)
    resp = client.post("/api/v1/cycles/", json={"start_date": "2024-01-15"})
    assert resp.status_code == 201
    assert resp.json()["start_date"] == "2024-01-15"


def test_get_cycles_list(client):
    _login(client)
    client.post("/api/v1/cycles/", json={"start_date": "2024-01-15"})
    resp = client.get("/api/v1/cycles/")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["start_date"] == "2024-01-15"


def test_get_cycle_by_id(client):
    _login(client)
    created = client.post("/api/v1/cycles/", json={"start_date": "2024-02-01"}).json()
    resp = client.get(f"/api/v1/cycles/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["id"] == created["id"]


def test_get_cycle_wrong_id(client):
    _login(client)
    resp = client.get(f"/api/v1/cycles/{_NONEXISTENT_UUID}")
    assert resp.status_code == 404


def test_patch_cycle(client):
    _login(client)
    created = client.post("/api/v1/cycles/", json={"start_date": "2024-03-01"}).json()
    resp = client.patch(f"/api/v1/cycles/{created['id']}", json={"notes": "updated note"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["notes"] == "updated note"
    assert data["start_date"] == "2024-03-01"


def test_delete_cycle(client):
    _login(client)
    created = client.post("/api/v1/cycles/", json={"start_date": "2024-04-01"}).json()
    resp = client.delete(f"/api/v1/cycles/{created['id']}")
    assert resp.status_code == 204


def test_get_deleted_cycle(client):
    _login(client)
    created = client.post("/api/v1/cycles/", json={"start_date": "2024-05-01"}).json()
    client.delete(f"/api/v1/cycles/{created['id']}")
    resp = client.get(f"/api/v1/cycles/{created['id']}")
    assert resp.status_code == 404


def test_no_token_returns_401(client):
    resp = client.get("/api/v1/cycles/")
    assert resp.status_code == 401


# --- Phase inference (pure unit tests) ---


def _make_user(cycle_length_override: int | None = None) -> User:
    return User(email="phase@example.com", hashed_password="h", cycle_length_override=cycle_length_override)


def _make_cycle(user_id, start: date, end: date | None = None) -> CycleEntry:
    return CycleEntry(user_id=user_id, start_date=start, end_date=end)


def test_infer_phase_no_cycles_returns_unknown():
    user = _make_user()
    result = infer_phase(date(2024, 1, 1), [], user)
    assert result.phase == Phase.UNKNOWN
    assert result.days_into_cycle == 0
    assert result.cycle_length == 0


def test_infer_phase_default_cycle_length_phases():
    user = _make_user()
    start = date(2024, 1, 1)
    cycles = [_make_cycle(user.id, start)]

    assert infer_phase(start, cycles, user).phase == Phase.MENSTRUAL
    assert infer_phase(start + timedelta(days=4), cycles, user).phase == Phase.MENSTRUAL
    assert infer_phase(start + timedelta(days=5), cycles, user).phase == Phase.FOLLICULAR
    assert infer_phase(start + timedelta(days=13), cycles, user).phase == Phase.OVULATORY
    assert infer_phase(start + timedelta(days=14), cycles, user).phase == Phase.OVULATORY
    assert infer_phase(start + timedelta(days=15), cycles, user).phase == Phase.LUTEAL


def test_infer_phase_uses_override_when_fewer_than_three_complete_cycles():
    user = _make_user(cycle_length_override=24)
    start = date(2024, 1, 1)
    cycles = [_make_cycle(user.id, start)]

    result = infer_phase(start + timedelta(days=9), cycles, user)
    assert result.cycle_length == 24
    assert result.phase == Phase.OVULATORY

    result_luteal = infer_phase(start + timedelta(days=11), cycles, user)
    assert result_luteal.phase == Phase.LUTEAL


def test_infer_phase_uses_rolling_average_of_last_three_complete_cycles():
    user = _make_user()
    c0_start = date(2024, 1, 1)
    c1_start = c0_start + timedelta(days=100)  # outlier gap, must be excluded from the average
    c2_start = c1_start + timedelta(days=30)
    c3_start = c2_start + timedelta(days=28)
    c4_start = c3_start + timedelta(days=26)

    cycles = [
        _make_cycle(user.id, c0_start),
        _make_cycle(user.id, c1_start),
        _make_cycle(user.id, c2_start),
        _make_cycle(user.id, c3_start),
        _make_cycle(user.id, c4_start),
    ]

    result = infer_phase(c4_start, cycles, user)
    assert result.cycle_length == 28
    assert result.phase == Phase.MENSTRUAL


def test_infer_phase_respects_explicit_end_date_for_menstrual_offset():
    user = _make_user()
    start = date(2024, 1, 1)
    end = start + timedelta(days=6)
    cycles = [_make_cycle(user.id, start, end)]

    assert infer_phase(start + timedelta(days=6), cycles, user).phase == Phase.MENSTRUAL
    assert infer_phase(start + timedelta(days=7), cycles, user).phase == Phase.FOLLICULAR


# --- Current phase endpoint ---


def test_current_phase_unknown_with_no_cycles(client):
    _login(client)
    resp = client.get("/api/v1/cycles/phase/current")
    assert resp.status_code == 200
    assert resp.json()["phase"] == "UNKNOWN"


def test_current_phase_menstrual(client):
    _login(client)
    start = (date.today() - timedelta(days=2)).isoformat()
    client.post("/api/v1/cycles/", json={"start_date": start})
    resp = client.get("/api/v1/cycles/phase/current")
    assert resp.status_code == 200
    data = resp.json()
    assert data["phase"] == "MENSTRUAL"
    assert data["days_into_cycle"] == 2
    assert data["cycle_length"] == 28


def test_current_phase_requires_auth(client):
    resp = client.get("/api/v1/cycles/phase/current")
    assert resp.status_code == 401


# --- Missed period warning on create ---


def test_create_cycle_missed_period_warning(client):
    _login(client)
    old_start = (date.today() - timedelta(days=50)).isoformat()
    client.post("/api/v1/cycles/", json={"start_date": old_start})
    resp = client.post("/api/v1/cycles/", json={"start_date": date.today().isoformat()})
    assert resp.status_code == 201
    assert resp.json()["missed_period_warning"] is True


def test_create_cycle_no_missed_period_warning(client):
    _login(client)
    resp = client.post("/api/v1/cycles/", json={"start_date": date.today().isoformat()})
    assert resp.status_code == 201
    assert resp.json()["missed_period_warning"] is False


# --- Workouts ---


def _create_workout(client: TestClient, **overrides) -> dict:
    body = {"date": "2024-06-01", "type": "strength", "duration_minutes": 60} | overrides
    resp = client.post("/api/v1/workouts/", json=body)
    assert resp.status_code == 201, resp.text
    return resp.json()


def _preset_id(client: TestClient, name: str = "Back Squat") -> str:
    presets = client.get("/api/v1/exercises/presets").json()
    return next(p["id"] for p in presets if p["name"] == name)


def test_create_workout(client):
    _login(client)
    data = _create_workout(client, rpe=7, notes="felt strong")
    assert data["type"] == "strength"
    assert data["rpe"] == 7
    assert data["is_planned"] is False
    assert data["is_template"] is False
    assert data["exercises"] == []


def test_create_workout_defaults_date_to_today(client):
    _login(client)
    resp = client.post("/api/v1/workouts/", json={"type": "yoga", "duration_minutes": 30})
    assert resp.status_code == 201
    assert resp.json()["date"] == date.today().isoformat()


def test_create_workout_invalid_fields(client):
    _login(client)
    assert client.post("/api/v1/workouts/", json={"type": "strength", "duration_minutes": 0}).status_code == 422
    assert (
        client.post("/api/v1/workouts/", json={"type": "strength", "duration_minutes": 30, "rpe": 11}).status_code
        == 422
    )
    assert client.post("/api/v1/workouts/", json={"type": "swimming", "duration_minutes": 30}).status_code == 422


def test_create_logged_workout_in_future_rejected(client):
    _login(client)
    future = (date.today() + timedelta(days=3)).isoformat()
    resp = client.post("/api/v1/workouts/", json={"date": future, "type": "cardio", "duration_minutes": 30})
    assert resp.status_code == 422


def test_create_planned_workout_in_future(client):
    _login(client)
    future = (date.today() + timedelta(days=3)).isoformat()
    data = _create_workout(client, date=future, is_planned=True)
    assert data["is_planned"] is True


def test_workouts_require_auth(client):
    assert client.get("/api/v1/workouts/").status_code == 401
    assert client.post("/api/v1/workouts/", json={"type": "strength", "duration_minutes": 60}).status_code == 401


def test_list_workouts_newest_first_and_filters(client):
    _login(client)
    _create_workout(client, date="2024-06-01", type="strength")
    _create_workout(client, date="2024-06-10", type="cardio")
    _create_workout(client, date="2024-06-20", type="strength")
    future = (date.today() + timedelta(days=2)).isoformat()
    _create_workout(client, date=future, is_planned=True)

    data = client.get("/api/v1/workouts/").json()
    assert [w["date"] for w in data] == [future, "2024-06-20", "2024-06-10", "2024-06-01"]

    by_type = client.get("/api/v1/workouts/", params={"type": "cardio"}).json()
    assert [w["date"] for w in by_type] == ["2024-06-10"]

    ranged = client.get("/api/v1/workouts/", params={"from": "2024-06-05", "to": "2024-06-15"}).json()
    assert [w["date"] for w in ranged] == ["2024-06-10"]

    logged = client.get("/api/v1/workouts/", params={"is_planned": "false"}).json()
    assert len(logged) == 3

    page = client.get("/api/v1/workouts/", params={"skip": 1, "limit": 2}).json()
    assert [w["date"] for w in page] == ["2024-06-20", "2024-06-10"]


def test_list_workouts_excludes_templates_by_default(client):
    _login(client)
    workout = _create_workout(client)
    client.post(f"/api/v1/workouts/{workout['id']}/save-as-template", json={"template_name": "Leg day"})

    history = client.get("/api/v1/workouts/").json()
    assert [w["id"] for w in history] == [workout["id"]]

    templates = client.get("/api/v1/workouts/", params={"is_template": "true"}).json()
    assert len(templates) == 1
    assert templates[0]["template_name"] == "Leg day"


def test_get_workout_with_exercises(client):
    _login(client)
    workout = _create_workout(client)
    client.post(f"/api/v1/workouts/{workout['id']}/exercises", json={"custom_name": "Sled push", "sets": 3})
    resp = client.get(f"/api/v1/workouts/{workout['id']}")
    assert resp.status_code == 200
    assert [e["custom_name"] for e in resp.json()["exercises"]] == ["Sled push"]


def test_get_workout_not_found(client):
    _login(client)
    assert client.get(f"/api/v1/workouts/{_NONEXISTENT_UUID}").status_code == 404


def test_get_other_users_workout_returns_404(client):
    _login(client, email="a@example.com")
    workout = _create_workout(client)
    _login(client, email="b@example.com")
    assert client.get(f"/api/v1/workouts/{workout['id']}").status_code == 404
    assert client.get("/api/v1/workouts/").json() == []


def test_patch_workout(client):
    _login(client)
    workout = _create_workout(client, rpe=5, notes="ok")
    resp = client.patch(f"/api/v1/workouts/{workout['id']}", json={"duration_minutes": 45, "rpe": None})
    assert resp.status_code == 200
    data = resp.json()
    assert data["duration_minutes"] == 45
    assert data["rpe"] is None
    assert data["notes"] == "ok"


def test_patch_workout_invalid(client):
    _login(client)
    workout = _create_workout(client)
    assert client.patch(f"/api/v1/workouts/{workout['id']}", json={"type": None}).status_code == 422
    future = (date.today() + timedelta(days=1)).isoformat()
    assert client.patch(f"/api/v1/workouts/{workout['id']}", json={"date": future}).status_code == 422
    assert client.patch(f"/api/v1/workouts/{_NONEXISTENT_UUID}", json={"rpe": 3}).status_code == 404


def test_delete_workout_cascades_exercises(client):
    _login(client)
    workout = _create_workout(client)
    exercise = client.post(f"/api/v1/workouts/{workout['id']}/exercises", json={"custom_name": "Plank hold"}).json()
    assert client.delete(f"/api/v1/workouts/{workout['id']}").status_code == 204
    assert client.get(f"/api/v1/workouts/{workout['id']}").status_code == 404
    assert client.patch(f"/api/v1/workouts/exercises/{exercise['id']}", json={"sets": 2}).status_code == 404


def test_delete_workout_not_found(client):
    _login(client)
    assert client.delete(f"/api/v1/workouts/{_NONEXISTENT_UUID}").status_code == 404


# --- Workout exercises ---


def test_add_exercise_from_preset(client):
    _login(client)
    workout = _create_workout(client)
    preset_id = _preset_id(client)
    resp = client.post(
        f"/api/v1/workouts/{workout['id']}/exercises",
        json={"exercise_preset_id": preset_id, "sets": 5, "reps": 5, "weight_kg": 82.5},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["exercise_preset_id"] == preset_id
    assert data["weight_kg"] == 82.5


def test_add_exercise_requires_name_or_preset(client):
    _login(client)
    workout = _create_workout(client)
    resp = client.post(f"/api/v1/workouts/{workout['id']}/exercises", json={"sets": 3})
    assert resp.status_code == 422


def test_add_exercise_unknown_preset(client):
    _login(client)
    workout = _create_workout(client)
    resp = client.post(f"/api/v1/workouts/{workout['id']}/exercises", json={"exercise_preset_id": _NONEXISTENT_UUID})
    assert resp.status_code == 422


def test_add_exercise_to_missing_workout(client):
    _login(client)
    resp = client.post(f"/api/v1/workouts/{_NONEXISTENT_UUID}/exercises", json={"custom_name": "X"})
    assert resp.status_code == 404


def test_update_exercise(client):
    _login(client)
    workout = _create_workout(client)
    exercise = client.post(
        f"/api/v1/workouts/{workout['id']}/exercises", json={"custom_name": "Sled push", "weight_kg": 40}
    ).json()
    resp = client.patch(f"/api/v1/workouts/exercises/{exercise['id']}", json={"reps": 10, "weight_kg": None})
    assert resp.status_code == 200
    assert resp.json()["reps"] == 10
    assert resp.json()["weight_kg"] is None


def test_update_exercise_cannot_clear_both_names(client):
    _login(client)
    workout = _create_workout(client)
    exercise = client.post(f"/api/v1/workouts/{workout['id']}/exercises", json={"custom_name": "Sled push"}).json()
    resp = client.patch(f"/api/v1/workouts/exercises/{exercise['id']}", json={"custom_name": None})
    assert resp.status_code == 422


def test_other_user_cannot_modify_exercise(client):
    _login(client, email="a@example.com")
    workout = _create_workout(client)
    exercise = client.post(f"/api/v1/workouts/{workout['id']}/exercises", json={"custom_name": "Sled push"}).json()
    _login(client, email="b@example.com")
    assert client.patch(f"/api/v1/workouts/exercises/{exercise['id']}", json={"sets": 1}).status_code == 404
    assert client.delete(f"/api/v1/workouts/exercises/{exercise['id']}").status_code == 404


def test_delete_exercise(client):
    _login(client)
    workout = _create_workout(client)
    exercise = client.post(f"/api/v1/workouts/{workout['id']}/exercises", json={"custom_name": "Sled push"}).json()
    assert client.delete(f"/api/v1/workouts/exercises/{exercise['id']}").status_code == 204
    assert client.get(f"/api/v1/workouts/{workout['id']}").json()["exercises"] == []


# --- Save as template ---


def test_save_as_template_copies_workout_and_exercises(client):
    _login(client)
    workout = _create_workout(client)
    client.post(f"/api/v1/workouts/{workout['id']}/exercises", json={"custom_name": "Sled push", "sets": 3})
    resp = client.post(f"/api/v1/workouts/{workout['id']}/save-as-template", json={"template_name": "Push day"})
    assert resp.status_code == 201
    template = resp.json()
    assert template["id"] != workout["id"]
    assert template["is_template"] is True
    assert template["template_name"] == "Push day"
    assert [(e["custom_name"], e["sets"]) for e in template["exercises"]] == [("Sled push", 3)]

    original = client.get(f"/api/v1/workouts/{workout['id']}").json()
    assert original["is_template"] is False


def test_save_as_template_errors(client):
    _login(client)
    workout = _create_workout(client)
    assert (
        client.post(f"/api/v1/workouts/{workout['id']}/save-as-template", json={"template_name": ""}).status_code == 422
    )
    assert (
        client.post(f"/api/v1/workouts/{_NONEXISTENT_UUID}/save-as-template", json={"template_name": "X"}).status_code
        == 404
    )


def test_rename_template(client):
    _login(client)
    workout = _create_workout(client)
    template = client.post(f"/api/v1/workouts/{workout['id']}/save-as-template", json={"template_name": "Old"}).json()
    resp = client.patch(f"/api/v1/workouts/{template['id']}", json={"template_name": "New"})
    assert resp.status_code == 200
    assert resp.json()["template_name"] == "New"


# --- Exercises ---


def test_list_presets_seeded(client):
    _login(client)
    resp = client.get("/api/v1/exercises/presets")
    assert resp.status_code == 200
    data = resp.json()
    assert 60 <= len(data) <= 80
    assert {"Push", "Pull", "Legs", "Core", "Cardio"} <= {p["category"] for p in data}


def test_list_presets_requires_auth(client):
    assert client.get("/api/v1/exercises/presets").status_code == 401


def test_last_logged_returns_most_recent_logged(client):
    _login(client)
    preset_id = _preset_id(client)
    older = _create_workout(client, date="2024-06-01")
    newer = _create_workout(client, date="2024-06-15")
    future = (date.today() + timedelta(days=2)).isoformat()
    planned = _create_workout(client, date=future, is_planned=True)
    for workout, weight in ((older, 60), (newer, 70), (planned, 100)):
        client.post(
            f"/api/v1/workouts/{workout['id']}/exercises",
            json={"exercise_preset_id": preset_id, "sets": 3, "reps": 8, "weight_kg": weight},
        )
    client.post(f"/api/v1/workouts/{newer['id']}/save-as-template", json={"template_name": "T"})

    resp = client.get(f"/api/v1/exercises/presets/{preset_id}/last-logged")
    assert resp.status_code == 200
    assert resp.json() == {"date": "2024-06-15", "sets": 3, "reps": 8, "weight_kg": 70.0}


def test_last_logged_none_when_never_logged(client):
    _login(client)
    resp = client.get(f"/api/v1/exercises/presets/{_preset_id(client)}/last-logged")
    assert resp.status_code == 200
    assert resp.json() is None


def test_last_logged_is_per_user(client):
    _login(client, email="a@example.com")
    preset_id = _preset_id(client)
    workout = _create_workout(client)
    client.post(f"/api/v1/workouts/{workout['id']}/exercises", json={"exercise_preset_id": preset_id, "sets": 3})
    _login(client, email="b@example.com")
    assert client.get(f"/api/v1/exercises/presets/{preset_id}/last-logged").json() is None


def test_last_logged_unknown_preset(client):
    _login(client)
    assert client.get(f"/api/v1/exercises/presets/{_NONEXISTENT_UUID}/last-logged").status_code == 404
