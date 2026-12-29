"""A save the form refuses keeps what was typed, and the notices are in the
reader's language (splent_framework.admin.Panel)."""

import pytest

from splent_framework.db import db
from splent_io.splent_feature_auth.repositories import UserRepository
from splent_io.splent_feature_partners.models import Partner


@pytest.fixture
def admin(test_client, no_access_policies):
    with test_client.application.app_context():
        user_id = (
            UserRepository()
            .create(
                email="screens-partners@example.com",
                password="analytical",
                active=True,
                role="admin",
            )
            .id
        )
    with test_client.session_transaction() as session:
        session["_user_id"] = str(user_id)
        session["_fresh"] = True
    return test_client


def _notices(client):
    with client.session_transaction() as session:
        return [text for _kind, text in session.pop("_flashes", [])]


def test_adding_editing_and_removing(admin):
    form = {"name": "First", "link": "Written", "order": "2"}
    assert admin.post("/admin/partners/new", data=form).status_code == 302
    (added,) = _notices(admin)
    assert "First" in added
    with admin.application.app_context():
        item = Partner.query.one()
        item_id = item.id
        assert (item.name, item.link, item.order) == ("First", "Written", 2)
    path = f"/admin/partners/{item_id}"
    assert "Written" in admin.get(path + "/edit").get_data(as_text=True)
    admin.post(path + "/edit", data={**form, "name": "Second"})
    with admin.application.app_context():
        assert db.session.get(Partner, item_id).name == "Second"
    admin.post(path + "/delete")
    with admin.application.app_context():
        assert Partner.query.count() == 0
    updated, removed = _notices(admin)
    assert "Second" in updated and "Second" in removed


@pytest.mark.parametrize("screen", ["new", "edit"])
def test_a_refused_save_keeps_what_was_typed(admin, screen):
    with admin.application.app_context():
        item = Partner(name="Stored")
        db.session.add(item)
        db.session.commit()
        path = f"{item.id}/edit" if screen == "edit" else "new"

    response = admin.post(
        f"/admin/partners/{path}", data={"name": "", "link": "https://typed.example"}
    )

    assert response.status_code == 400
    assert "https://typed.example" in response.get_data(as_text=True)
    with admin.application.app_context():
        assert Partner.query.one().name == "Stored"
