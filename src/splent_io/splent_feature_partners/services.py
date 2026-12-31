from splent_io.splent_feature_partners.models import KINDS, Partner
from splent_io.splent_feature_partners.repositories import PartnersRepository
from splent_framework.db import db
from splent_framework.services.BaseService import BaseService


class PartnersService(BaseService):
    """Collaborating organisations shown on the homepage, each with a logo."""

    def __init__(self):
        super().__init__(PartnersRepository())

    def active_partners(self):
        """Active partners in display order.

        A partner without a logo is still a partner: the strip renders its
        name as a wordmark until somebody uploads the logo, so a sponsor
        confirmed the day before the event appears the same day. Only
        nameless AND logoless rows are skipped, having nothing to show.
        """
        return [
            partner
            for partner in self.repository.active_in_order()
            if partner.media is not None or (partner.name or "").strip()
        ]

    def active_by_kind(self):
        """``{kind: [partners]}`` of the active ones, sponsors first, without
        the kinds nobody is."""
        partners = self.active_partners()
        found = {kind: [p for p in partners if p.kind == kind] for kind in KINDS}
        return {kind: group for kind, group in found.items() if group}

    def all_partners(self):
        return self.repository.in_order()

    def get(self, partner_id):
        return self.repository.get_by_id(partner_id)

    def create(self, **data):
        partner = Partner(**data)
        db.session.add(partner)
        db.session.commit()
        return partner

    def update(self, partner, **data):
        for key, value in data.items():
            setattr(partner, key, value)
        db.session.commit()
        return partner

    def delete(self, partner):
        db.session.delete(partner)
        db.session.commit()
