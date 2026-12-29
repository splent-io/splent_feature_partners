"""Sponsors, collaborators and partners, each under a heading of its own."""

from types import SimpleNamespace

import pytest

from splent_framework.db import db
from splent_io.splent_feature_partners import hooks
from splent_io.splent_feature_partners.models import Partner
from splent_io.splent_feature_partners.routes import _errors
from splent_io.splent_feature_partners.services import PartnersService


def _add(**kinds):
    for name, kind in kinds.items():
        db.session.add(Partner(name=name, **({"kind": kind} if kind else {})))
    db.session.commit()


def _strips(app, monkeypatch):
    monkeypatch.setattr(hooks, "request", SimpleNamespace(endpoint="public.index"))
    with app.test_request_context("/"):
        return str(hooks.partners_section())


def test_a_partner_is_only_a_partner_unless_said(test_app, clean_database):
    _add(Acme=None)

    assert Partner.query.one().kind == "partner"
    assert not Partner.query.one().is_collaborator


def test_the_kinds_nobody_is_are_left_out(test_app, clean_database):
    _add(A="partner", B="sponsor")

    found = PartnersService().active_by_kind()

    assert list(found) == ["sponsor", "partner"]


def test_each_kind_has_its_own_strip(test_app, clean_database, monkeypatch):
    _add(Uni=None, Bank="sponsor", Club="collaborator")

    html = _strips(test_app, monkeypatch)

    assert html.count("<section") == 3
    order = ["Sponsors", "Bank", "Collaborators", "Club", "Collaborating", "Uni"]
    places = [html.index(text) for text in order]
    assert places == sorted(places)


def test_without_kinds_the_homepage_is_as_it_was(test_app, clean_database, monkeypatch):
    _add(Uni=None, Lab=None)

    html = _strips(test_app, monkeypatch)

    assert html.count("<section") == 1
    assert "Collaborating organisations" in html


def test_without_partners_there_is_nothing(test_app, clean_database, monkeypatch):
    assert _strips(test_app, monkeypatch) == ""


@pytest.mark.parametrize("kind,refused", [("sponsor", 0), ("owner", 1), ("", 1)])
def test_a_kind_out_of_the_list_is_refused(test_app, kind, refused):
    with test_app.test_request_context():
        assert len(_errors({"name": "x", "kind": kind})) == refused
