"""Salted password hashing and login. Users are kept in our own hash table."""

import hashlib
import os
from dsa.hash_table import HashTable


def mk_hash(pw, salt):
    return hashlib.sha256((salt + pw).encode()).hexdigest()


def new_user(pw, role):
    """(salted hash, role, salt). Never store the password itself."""
    salt = os.urandom(8).hex()
    return (mk_hash(pw, salt), role, salt)


def check_pw(name, pw):
    u = USERS.get(name)
    return bool(u) and u[0] == mk_hash(pw, u[2])


USERS = HashTable.from_pairs([("jaweria", new_user("user123", "User")), ("tariq", new_user("tech123", "Technician")),
                             ("admin", new_user("admin123", "Admin"))])  # own hash table with chaining
