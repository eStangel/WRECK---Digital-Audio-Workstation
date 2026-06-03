"""Tests for the auth flow: register -> token -> access a gated route.

These use `auth_client`, which does NOT stub get_current_user, so the real JWT
and password verification run.
"""


def test_protected_route_requires_token(auth_client):
    resp = auth_client.get("/projects")
    assert resp.status_code == 401


def test_register_login_and_access(auth_client):
    reg = auth_client.post("/register", data={
        "username": "alice",
        "password": "s3cret-pass",
        "full_name": "Alice Example",
    })
    assert reg.status_code == 200
    assert reg.json()["username"] == "alice"

    token_resp = auth_client.post("/token", data={
        "username": "alice",
        "password": "s3cret-pass",
    })
    assert token_resp.status_code == 200
    token = token_resp.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}

    me = auth_client.get("/users/me/", headers=headers)
    assert me.status_code == 200
    assert me.json()["username"] == "alice"

    # the token now unlocks the gated routers
    assert auth_client.get("/projects", headers=headers).status_code == 200


def test_login_wrong_password(auth_client):
    auth_client.post("/register", data={
        "username": "bob",
        "password": "correct-pass",
        "full_name": "Bob Example",
    })
    resp = auth_client.post("/token", data={
        "username": "bob",
        "password": "wrong-pass",
    })
    assert resp.status_code == 401


def test_register_duplicate_username(auth_client):
    payload = {"username": "carol", "password": "pw", "full_name": "Carol"}
    assert auth_client.post("/register", data=payload).status_code == 200
    dup = auth_client.post("/register", data=payload)
    assert dup.status_code == 400