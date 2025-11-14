import pytest
from app.main import app, get_db
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

def author_payload(name = "Yi Zheng", email = "yz@example.com", year = 2003):
    return {"name": name, "email": email, "year_started": year}

def test_create_author_ok(client):
    r = client.post("/api/authors", json = author_payload())
    assert r.status_code == 201
    assert r.json() == author_payload()

def test_create_author_duplicate_email(client):
    client.post("/api/authors", json = author_payload())
    r = client.post("/api/authors", json = author_payload(name ="Test"))
    assert r.status_code == 409
    assert "author email already exists" in r.json["details"].lower()

def test_list_author_ok(client):
    client.post("/api/authors", json = author_payload())
    r = client.get("/api/authors")
    assert r.status_code == 200
    assert r.json() == [author_payload()]

def test_list_empty_author(client):
    r = client.get("/api/authors")
    assert r.status_code == 200
    assert r.json() == []

def test_get_author_by_id_ok(client):
    client.post("/api/authors", json = author_payload())
    r = client.get("/api/authors/1")
    assert r.status_code == 200
    assert r.json() == author_payload()

def test_get_author_by_id_not_found(client):
    client.post("/api/authors", json = author_payload())
    r = client.get("/api/authors/2")
    assert r.status_code == 404
    assert "author not found" in r.json["details"].lower()

def test_full_replace_author_ok(client):
    client.post("/api/authors", json = author_payload())
    r = client.put("/api/authors/1", json = author_payload(name ="Test", email = "test@example.com", year = 2004))
    assert r.status_code == 200
    
