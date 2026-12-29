from flask import render_template
from flask_babel import gettext as _

from splent_io.splent_feature_partners import partners_bp
from splent_io.splent_feature_partners.models import KINDS, Partner
from splent_framework.admin import Panel
from splent_framework.decorators.decorators import role_required
from splent_framework.rich_text import is_safe_url
from splent_framework.roles import PANEL_ROLES
from splent_framework.services.service_locator import service_proxy


# =====================================================================
# PUBLIC
# =====================================================================
@partners_bp.route("/partners", methods=["GET"])
def index():
    return render_template("partners/index.html")


# =====================================================================
# ADMIN — domain-specific management (the "plugin" screen)
# =====================================================================
def _images():
    """Image-only media items offered in the picker."""
    return [m for m in service_proxy("MediaService").list_recent() if m.is_image]


def _errors(data):
    errors = []
    if not data.get("name") and not data.get("media_id"):
        errors.append(_("Give the partner a name or a logo."))
    if data.get("kind", KINDS[0]) not in KINDS:
        errors.append(_("Choose what the organisation is from the list."))
    # The link goes into the href of the public strip, so a javascript: or
    # data: address would run in the browser of whoever clicks a logo.
    if not is_safe_url(data.get("link") or None):
        errors.append(
            _(
                "The link address must start with http://, https:// or mailto:, "
                "or be a path on this site."
            )
        )
    return errors


panel = Panel(
    partners_bp,
    Partner,
    title="name",
    required=False,
    order=("order", "id"),
    check=_errors,
)
admin = partners_bp.group("/admin/partners", role_required(*PANEL_ROLES))


@admin.get("")
def admin_index():
    return panel.index()


@admin.route("/new", methods=["GET", "POST"])
def admin_new():
    return panel.new(media=_images())


@admin.route("/<int:id>/edit", methods=["GET", "POST"])
def admin_edit(id):
    return panel.edit(id, media=_images())


@admin.post("/<int:id>/delete")
def admin_delete(id):
    return panel.delete(id)
