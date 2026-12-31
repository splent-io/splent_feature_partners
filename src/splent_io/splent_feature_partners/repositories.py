from splent_io.splent_feature_partners.models import Partner
from splent_framework.repositories.BaseRepository import BaseRepository


class PartnersRepository(BaseRepository):
    def __init__(self):
        super().__init__(Partner)

    def in_order(self) -> list[Partner]:
        return Partner.query.order_by(Partner.order.asc(), Partner.id.asc()).all()

    def active_in_order(self) -> list[Partner]:
        return (
            Partner.query.filter_by(active=True)
            .order_by(Partner.order.asc(), Partner.id.asc())
            .all()
        )
