"""Skip upstream tests that read upstream's own page chrome, which this fork replaces.

Loaded with ``-p apps.tabler.pytest_plugin`` from ``addopts`` in ``pyproject.toml``.
Each file below asserts markup that only upstream's header, sidebar or palette
menu draws (``.topbar-nav-auto``, the ``<details class="topbar-menu">`` Menu,
the drawn wordmark, ``.palette-swatch`` buttons). The Tabler shell has its own
navbar (collapsing on small screens), logo and settings panel, so the files are
skipped, not edited: upstream's copies stay mergeable. Where the behaviour
behind a test still applies, a Tabler test covers it (named in the reason).

Add a file here only when it tests upstream chrome the Tabler shell doesn't
render; a test of behaviour (a form, a message, a header tag) gets ported.
A key may also be one test's node id (``file::Class::test``), for a file whose
other tests still apply.
"""

from __future__ import annotations

import pytest

UPSTREAM_CHROME_TESTS: dict[str, str] = {
    "apps/smallstack/tests/test_aria_current.py": (
        "counts upstream's nav link classes; Tabler's navbar is covered by "
        "apps/tabler/tests/test_navbar_aria_current.py"
    ),
    "apps/smallstack/tests/test_brand_name_wordmark.py": "upstream's drawn wordmark; Tabler shows the brand logo",
    "apps/smallstack/tests/test_sidebar_carries_topbar_nav.py": "upstream's sidebar; Tabler has no sidebar",
    "apps/smallstack/tests/test_topbar_menu_without_sidebar.py": (
        "upstream's topbar Menu; Tabler's navbar collapses on small screens"
    ),
    "apps/smallstack/tests/test_site_default_palette.py": (
        "upstream's palette swatches; Tabler picks colours in its settings panel"
    ),
    "apps/website/tests/test_public_menu.py": "upstream's public header Menu; the Tabler navbar replaces it",
    "apps/smallstack/tests/test_smallstack.py::TestTopbarNav::test_topbar_nav_renders": (
        "upstream's top bar (.topbar-nav-auto); Tabler's navbar is covered by "
        "apps/tabler/tests/test_navbar_aria_current.py"
    ),
    "apps/smallstack/tests/test_smallstack.py::TestTopbarNav::test_enabled_with_items": (
        "upstream's top bar (nav.topbar-nav); Tabler's navbar draws the nav registry itself"
    ),
    "apps/dashboards/tests/test_px4_load_order.py::test_the_omnibar_overlay_css_isnt_render_blocking": (
        "upstream's topbar omnibar trigger; the Tabler navbar has no omnibar"
    ),
    "apps/dashboards/tests/test_px4_load_order.py::test_the_dashboard_page_leaves_out_the_admin_form_styles": (
        "asserts every other page loads Django admin's forms.css; the Tabler shell loads none"
    ),
}


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    for item in items:
        path = item.nodeid.split("::", 1)[0]
        reason = UPSTREAM_CHROME_TESTS.get(item.nodeid.split("[", 1)[0]) or UPSTREAM_CHROME_TESTS.get(path)
        if reason:
            item.add_marker(pytest.mark.skip(reason=f"Tabler fork: {reason}"))
