"""Only the panel's accounts manage the partners.

The admin screens only asked for a login, so any registered account could
change the partners, and the sidebar offered the link to everyone.
"""

from splent_io.splent_feature_auth.repositories import UserRepository


def _account(test_client, email, role):
    with test_client.application.app_context():
        user = UserRepository().create(
            email=email, password="analytical", active=True, role=role
        )
        return user.id


def _sign_in(test_client, email, role):
    user_id = _account(test_client, email, role)
    with test_client.session_transaction() as session:
        session["_user_id"] = str(user_id)
        session["_fresh"] = True


def test_anonymous_is_sent_to_log_in(test_client):
    response = test_client.get("/admin/partners")
    assert response.status_code == 302


def test_a_plain_account_is_refused(test_client):
    _sign_in(test_client, "user-partners@example.com", "user")
    assert test_client.get("/admin/partners").status_code == 403


def test_an_admin_gets_in(test_client):
    _sign_in(test_client, "admin-partners@example.com", "admin")
    assert test_client.get("/admin/partners").status_code == 200


def test_the_sidebar_link_is_only_for_admins(test_client):
    from splent_io.splent_feature_partners.hooks import partners_admin_link

    user_id = _account(test_client, "other-partners@example.com", "user")
    with test_client.application.test_request_context():
        from flask_login import login_user
        from splent_framework.db import db
        from splent_io.splent_feature_auth.models import User

        login_user(db.session.get(User, user_id))
        assert partners_admin_link() == ""


def test_a_link_that_would_run_script_is_refused(test_client):
    """The link goes into the public strip's href, so javascript: would run
    in the browser of whoever clicks the logo."""
    _sign_in(test_client, "admin-links@example.com", "admin")

    response = test_client.post(
        "/admin/partners/new",
        data={"name": "Trap", "link": "javascript:alert(1)", "active": "1"},
        follow_redirects=True,
    )

    assert b"The link address must start with" in response.data
    with test_client.application.app_context():
        from splent_io.splent_feature_partners.models import Partner

        assert Partner.query.filter_by(name="Trap").count() == 0


def test_a_stored_bad_link_points_nowhere(test_client):
    """One stored before the form checked it is drawn without its href."""
    with test_client.application.test_request_context():
        from flask import render_template

        html = render_template(
            "partners/strip.html",
            partners=[
                type(
                    "P",
                    (),
                    {"name": "Old", "link": "javascript:alert(1)", "logo_url": None},
                )()
            ],
            cfg={"title": ""},
        )
    assert "javascript:" not in html


def test_numbers_that_are_not_numbers_take_their_defaults(test_client):
    """A position typed as "2a" or a logo id that is not one answered a 500."""
    _sign_in(test_client, "admin-order@example.com", "admin")

    response = test_client.post(
        "/admin/partners/new",
        data={"name": "Typo", "order": "2a", "media_id": "x", "active": "1"},
    )

    assert response.status_code in (200, 302)
    with test_client.application.app_context():
        from splent_io.splent_feature_partners.models import Partner

        partner = Partner.query.filter_by(name="Typo").one()
        assert (partner.order, partner.media_id) == (0, None)


def test_every_admin_screen_refuses_a_plain_account(test_client):
    _sign_in(test_client, "every-partners@example.com", "user")
    rules = [
        rule
        for rule in test_client.application.url_map.iter_rules()
        if rule.rule.startswith("/admin/partners")
    ]
    assert len(rules) == 4
    for rule in rules:
        address = rule.rule.replace("<int:id>", "1")
        for method in rule.methods - {"HEAD", "OPTIONS"}:
            assert test_client.open(address, method=method).status_code == 403
