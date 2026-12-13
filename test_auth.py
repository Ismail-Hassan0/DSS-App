"""Quick checks for the login store:  python test_auth.py"""
import pathlib, tempfile
import auth

p = pathlib.Path(tempfile.mkdtemp()) / "users.json"
u, e = auth.create_user("Acme", "Boss@Acme.com", "secret1", p); assert u and u["email"] == "boss@acme.com", e
assert "secret1" not in p.read_text()                       # never stored in clear text
assert auth.create_user("Acme", "boss@acme.com", "secret1", p)[1]   # duplicate email refused
assert auth.create_user("Acme", "not-an-email", "secret1", p)[1]
assert auth.create_user("Acme", "x@y.com", "123", p)[1]     # too short
assert auth.check_login("BOSS@acme.com", "secret1", p)[0]["company"] == "Acme"
assert auth.check_login("boss@acme.com", "wrong", p)[0] is None
assert auth.check_login("nobody@acme.com", "secret1", p)[0] is None
print("ALL AUTH TESTS PASSED")
