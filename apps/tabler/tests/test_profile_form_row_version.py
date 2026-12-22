"""Tabler's profile edit page keeps upstream's row versions (v0.40 puts the profile on them).

``apps/tabler/templates/profile/profile_edit.html`` shadows upstream's, so it
must post back the version the page opened at, and show the refusal when the
profile was saved in between.
"""

from __future__ import annotations

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

pytestmark = pytest.mark.django_db

TABLER_FORM = "apps/tabler/templates/profile/profile_edit.html"


@pytest.fixture
def client_() -> Client:
    user = get_user_model().objects.create_user("rv_profile", "rvp@x.test", "x")
    client = Client(SERVER_NAME="localhost")
    client.force_login(user)
    return client


def test_the_tabler_profile_form_carries_the_version(client_: Client) -> None:
    resp = client_.get(reverse("profile_edit"))
    assert any(t.origin.name.endswith(TABLER_FORM) for t in resp.templates if t.origin), "not the Tabler form"
    assert 'name="_row_version" value="' in resp.content.decode()


def test_a_stale_profile_save_is_refused_and_says_so(client_: Client) -> None:
    resp = client_.post(reverse("profile_edit"), {"_row_version": "0" * 32, "email": "rvp@x.test"})
    assert resp.status_code == 200
    html = resp.content.decode()
    assert 'class="alert alert-danger crud-form-errors"' in html and "since you opened it" in html
    assert "stale-version-reload" in html
