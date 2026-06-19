#!/usr/bin/env python3
"""
Création des collections PocketBase — SMB Bureau
Usage : python3 setup_collections.py
"""
import requests
import getpass
import json
import sys

# PocketBase est accessible via Caddy (port 80), pas directement sur 8090
PB_URL = "http://localhost"


def auth(email, password):
    for endpoint in ["/api/collections/_superusers/auth-with-password", "/api/admins/auth-with-password"]:
        r = requests.post(f"{PB_URL}{endpoint}", json={"identity": email, "password": password})
        if r.status_code == 200:
            return r.json().get("token")
    print(f"Echec authentification : {r.text}")
    sys.exit(1)


def get_collection_id(headers, name):
    r = requests.get(f"{PB_URL}/api/collections/{name}", headers=headers)
    if r.status_code == 200:
        return r.json()["id"]
    return None


def create_collection(headers, collection):
    # Toujours vérifier si la collection existe déjà
    existing_id = get_collection_id(headers, collection["name"])
    if existing_id:
        print(f"  ~ '{collection['name']}' existe déjà, réutilisation (id: {existing_id})")
        return existing_id

    r = requests.post(f"{PB_URL}/api/collections", headers=headers, json=collection)
    if r.status_code == 200:
        data = r.json()
        print(f"  ✓ '{collection['name']}' créée")
        return data["id"]
    print(f"  ✗ '{collection['name']}' : {r.text}")
    return None


def field(type_, name, required=False, **kwargs):
    return {"type": type_, "name": name, "required": required, **kwargs}


def select_field(name, values, required=False, max_select=1):
    # PocketBase v0.22+ : options à plat, pas imbriquées
    return {
        "type": "select",
        "name": name,
        "required": required,
        "maxSelect": max_select,
        "values": values,
    }


def relation_field(name, collection_id, required=False, max_select=1):
    # PocketBase v0.22+ : options à plat, pas imbriquées
    return {
        "type": "relation",
        "name": name,
        "required": required,
        "collectionId": collection_id,
        "cascadeDelete": False,
        "maxSelect": max_select,
    }


# =============================================================================
print("\n=== Configuration des collections PocketBase — SMB Bureau ===\n")
email = input("Email superadmin : ").strip()
password = getpass.getpass("Mot de passe : ")

token = auth(email, password)
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
print("  ✓ Authentifié\n")

ids = {}

# =============================================================================
print("1/6 — Collection 'members'")
ids["members"] = create_collection(headers, {
    "name": "members",
    "type": "base",
    "fields": [
        field("text",  "name",   required=True),
        field("email", "email",  required=True),
        field("text",  "phone"),
        field("text",  "role",   required=True),
        field("bool",  "active"),
    ]
})

# =============================================================================
print("2/6 — Collection 'meetings'")
ids["meetings"] = create_collection(headers, {
    "name": "meetings",
    "type": "base",
    "fields": [
        field("text", "title",    required=True),
        field("date", "date",     required=True),
        field("text", "location"),
        select_field("status", ["draft", "in_progress", "finalized"], required=True),
        field("editor", "notes"),
    ]
})

# =============================================================================
print("3/6 — Collection 'meeting_attendees'")
ids["meeting_attendees"] = create_collection(headers, {
    "name": "meeting_attendees",
    "type": "base",
    "fields": [
        relation_field("meeting", ids["meetings"], required=True),
        relation_field("member",  ids["members"],  required=True),
        field("bool", "present"),
    ]
})

# =============================================================================
print("4/6 — Collection 'agenda_items'")
ids["agenda_items"] = create_collection(headers, {
    "name": "agenda_items",
    "type": "base",
    "fields": [
        relation_field("meeting", ids["meetings"], required=True),
        field("number", "order",   required=True),
        field("text",   "title",   required=True),
        field("editor", "content"),
    ]
})

# =============================================================================
print("5/6 — Collection 'decisions'")
ids["decisions"] = create_collection(headers, {
    "name": "decisions",
    "type": "base",
    "fields": [
        relation_field("meeting",     ids["meetings"],      required=True),
        relation_field("agenda_item", ids["agenda_items"]),
        relation_field("assigned_to", ids["members"]),
        field("text",   "title",        required=True),
        field("editor", "description"),
        select_field("status", ["pending", "approved", "rejected", "deferred"], required=True),
        field("bool", "vote_required"),
        field("date", "due_date"),
    ]
})

# =============================================================================
print("6/6 — Collection 'votes'")
ids["votes"] = create_collection(headers, {
    "name": "votes",
    "type": "base",
    "fields": [
        relation_field("decision", ids["decisions"], required=True),
        relation_field("member",   ids["members"],   required=True),
        select_field("choice", ["yes", "no", "abstain"]),
        field("date", "voted_at"),
        field("text", "token"),   # token URL pour vote WhatsApp
    ]
})

# =============================================================================
print(f"\n=== Terminé — {sum(1 for v in ids.values() if v)} collections créées ===\n")
