import pytest
from app import User
from flask_login import current_user

def test_register_and_login(client, app):
    # Test registration
    r = client.post("/register", data={"username": "testuser", "password": "password"}, follow_redirects=True)
    assert r.status_code == 200
    assert b"Hi, <strong>testuser</strong>!" in r.data
    assert "1" in app.users

def test_logout(client):
    client.post("/register", data={"username": "testuser", "password": "password"}, follow_redirects=True)
    r = client.get("/logout", follow_redirects=True)
    assert r.status_code == 200
    assert b"Please <a href=\"/login\">login</a>" in r.data

def test_private_notes(client, app):
    # Register first user
    client.post("/register", data={"username": "user1", "password": "password"}, follow_redirects=True)
    client.post("/notes/new", data={"title": "Note 1", "body": "Body 1"}, follow_redirects=True)
    
    # Logout
    client.get("/logout")
    
    # Register second user
    client.post("/register", data={"username": "user2", "password": "password"}, follow_redirects=True)
    client.post("/notes/new", data={"title": "Note 2", "body": "Body 2"}, follow_redirects=True)
    
    # Check that user2 only sees their note
    r = client.get("/")
    assert b"Note 2" in r.data
    assert b"Note 1" not in r.data
    
    # Logout and login back as user1
    client.get("/logout")
    client.post("/login", data={"username": "user1", "password": "password"}, follow_redirects=True)
    
    # Check that user1 only sees their note
    r = client.get("/")
    assert b"Note 1" in r.data
    assert b"Note 2" not in r.data

def test_unauthenticated_redirect(client):
    r = client.get("/notes/new")
    assert r.status_code == 302
    assert "/login" in r.headers["Location"]

def test_cannot_delete_other_user_note(client, app):
    # User 1 creates a note
    client.post("/register", data={"username": "user1", "password": "password"}, follow_redirects=True)
    client.post("/notes/new", data={"title": "Note 1", "body": "Body 1"}, follow_redirects=True)
    
    # User 2 tries to delete it
    client.get("/logout")
    client.post("/register", data={"username": "user2", "password": "password"}, follow_redirects=True)
    
    # Note index is 0
    r = client.post("/notes/0/delete")
    assert r.status_code == 403
    assert len(app.notes) == 1
