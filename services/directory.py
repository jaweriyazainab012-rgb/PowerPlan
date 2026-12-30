"""Directories searched by name: usernames and areas, each kept in a binary search tree."""

from dsa.bst import BST
from data.seed_data import AREAS
from services.auth import USERS


def user_directory():
    """BST of username -> role."""
    t = BST()
    for name in USERS:
        t.insert(name, USERS[name][1])
    return t


def search_users(prefix):
    """Usernames starting with prefix, in alphabetical order (in-order walk of the BST)."""
    return [name for name, _ in user_directory().starts_with(prefix.lower())]


def area_directory():
    """BST of lower-case area name -> area code."""
    t = BST()
    for code, info in AREAS.items():
        t.insert(info[0].lower(), code)
    return t


def search_areas(prefix):
    """Area codes whose name starts with prefix, in alphabetical order of the name."""
    return [code for _, code in area_directory().starts_with(prefix.lower())]
