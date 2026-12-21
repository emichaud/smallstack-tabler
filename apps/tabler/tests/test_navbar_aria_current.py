"""The Tabler navbar says which link is the current page (upstream G6-6, in Tabler form).

A link to the current page carries ``aria-current="page"`` and no other link
does. A dropdown whose child is current marks its section on the
``<li class="nav-item active">`` (Tabler's own styling hook), never on the
``href="#"`` toggle, which isn't a page.
"""

from __future__ import annotations

import re

import pytest
from django.contrib.auth import get_user_model
from django.test import Client

pytestmark = pytest.mark.django_db

_NAVBAR = re.compile(r'<header\b[^>]*class="navbar\b.*?</header>', re.S)
_A = re.compile(r"<a\b[^>]*>", re.S)


def _navbar(path: str, superuser: bool = False) -> str:
    client = Client(SERVER_NAME="localhost")
    if superuser:
        client.force_login(get_user_model().objects.create_superuser("nav_ac", "nav@x.test", "x"))
    html = client.get(path).content.decode()
    found = _NAVBAR.search(html)
    assert found, f"no Tabler navbar on {path}"
    return found.group(0)


def _classes(tag: str) -> list[str]:
    found = re.search(r'class="([^"]*)"', tag)
    return found.group(1).split() if found else []


def _links(navbar: str) -> tuple[list[str], list[str]]:
    active, current = [], []
    for tag in _A.findall(navbar):
        if "active" in _classes(tag):
            active.append(tag)
        if 'aria-current="page"' in tag:
            current.append(tag)
    return active, current


@pytest.mark.parametrize(("path", "superuser"), [("/smallstack/help/", False), ("/smallstack/help/", True)])
def test_the_current_links_and_only_they_carry_aria_current(path: str, superuser: bool) -> None:
    active, current = _links(_navbar(path, superuser))
    assert active, f"no current link in the navbar on {path}"
    assert active == current


def test_a_toggle_is_never_marked_current() -> None:
    navbar = _navbar("/smallstack/help/")
    for tag in _A.findall(navbar):
        if 'href="#"' in tag:
            assert "aria-current" not in tag
            assert "active" not in _classes(tag)
    assert re.search(r'<li class="nav-item dropdown\s+active\s*">', navbar), "the Help section isn't marked"
