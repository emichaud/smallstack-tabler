"""Tabler's generic CRUD form keeps upstream's row versions (v0.39 "edits that don't overwrite each other").

``apps/tabler/templates/smallstack/crud/object_form.html`` shadows upstream's,
so it must post back the version the page opened at, and show the refusal, a
non-field error, when someone saved in between. The blog edit page is used
because it has no form template of its own.
"""

from __future__ import annotations

from typing import Any

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

from apps.blog.models import Blog
from apps.smallstack import row_versions

pytestmark = pytest.mark.django_db

TABLER_FORM = "apps/tabler/templates/smallstack/crud/object_form.html"


@pytest.fixture
def owner_client() -> tuple[Client, Blog]:
    owner = get_user_model().objects.create_superuser("rv_owner", "rv@x.test", "x")
    blog = Blog.objects.create(name="Field Notes", slug="field-notes", owner=owner, visibility=Blog.Visibility.PUBLIC)
    client = Client(SERVER_NAME="localhost")
    client.force_login(owner)
    return client, blog


def _form(blog: Blog, **changes: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "name": blog.name,
        "slug": blog.slug,
        "tagline": blog.tagline,
        "description": blog.description,
        "visibility": blog.visibility,
        "newsletter_from_name": blog.newsletter_from_name,
        "newsletter_reply_to": blog.newsletter_reply_to,
        "newsletter_footer_markdown": blog.newsletter_footer_markdown,
        "email_template": blog.email_template,
        "mailer_alias": blog.mailer_alias,
    }
    if blog.double_opt_in:
        data["double_opt_in"] = "on"
    data.update(changes)
    return {k: ("" if v is None else v) for k, v in data.items()}


def test_the_tabler_form_carries_the_version(owner_client: tuple[Client, Blog]) -> None:
    client, blog = owner_client
    resp = client.get(reverse("blog/blogs-update", kwargs={"pk": blog.pk}))
    assert any(t.origin.name.endswith(TABLER_FORM) for t in resp.templates if t.origin), "not the Tabler form"
    assert f'name="_row_version" value="{row_versions.version_of(blog)}"' in resp.content.decode()


def test_a_stale_save_is_refused_and_says_so(owner_client: tuple[Client, Blog]) -> None:
    client, blog = owner_client
    url = reverse("blog/blogs-update", kwargs={"pk": blog.pk})
    version = row_versions.version_of(blog)
    Blog.objects.filter(pk=blog.pk).update(name="Moved meanwhile")
    blog.refresh_from_db()
    assert row_versions.version_of(blog) != version
    resp = client.post(url, _form(blog, name="Mine", _row_version=version))
    assert resp.status_code == 200
    html = resp.content.decode()
    assert 'class="alert alert-danger crud-form-errors"' in html and "Someone saved this since you opened it" in html
    blog.refresh_from_db()
    assert blog.name == "Moved meanwhile"
