"""Idempotent Lilly setup. Runs after install and after EVERY migrate, so
upgrading frappe/erpnext/hrms (which re-syncs standard records) never wipes it.

Each step runs in its own savepoint: one failure is logged and never blocks migrate.
"""

import frappe

from lilly_branding.setup import business

SUPPORT = "support@lilly.lk"
LOGO = "/assets/lilly_branding/images/lilly-wordmark.svg"
FAVICON = "/assets/lilly_branding/images/lilly-favicon.svg"
FOOTER = f"Lilly. Need help? Contact {SUPPORT}"
EMAIL_FOOTER = (
	'<div style="padding:8px;text-align:center;color:#5A5A5A;font-size:12px">'
	f'Lilly &middot; Need help? <a href="mailto:{SUPPORT}">{SUPPORT}</a></div>'
)

# Standard Desktop Icons re-labelled for Lilly (primary keys unchanged so apps keep working)
DESKTOP_ICONS = {
	"ERPNext": {"label": "Lilly Operations", "hidden": 0},
	"Frappe HR": {"label": "Lilly HR", "hidden": 0},
	"Framework": {"label": "Lilly Admin", "hidden": 0},
}

HELP_LABELS_TO_HIDE = {
	"About", "Documentation", "User Forum", "Report an Issue", "Frappe Support", "Frappe School",
	"Keyboard Shortcuts", "Frappe Cloud", "Help",
}  # lilly-allow


def after_install():
	apply_branding()


def after_migrate():
	apply_branding()


def run_step(step):
	sp = f"lilly_{step.__name__}"[:40]
	try:
		frappe.db.savepoint(sp)
		step()
	except Exception:
		try:
			frappe.db.rollback(save_point=sp)
		except Exception:
			pass
		frappe.log_error(title=f"lilly_branding: {step.__name__} failed")


def apply_branding():
	steps = (
		_website_settings,
		_navbar_settings,
		_system_settings,
		_email_footer,
		_desktop_icons,
		business.roles,
		business.custom_fields,
		business.letter_head,
		business.print_formats,
		business.number_cards,
		business.workspaces,
		business.workspace_sidebars,
	)
	for step in steps:
		run_step(step)
	frappe.db.commit()  # nosemgrep
	frappe.clear_cache()


def _set(doctype, values):
	meta = frappe.get_meta(doctype)
	for field, value in values.items():
		if meta.has_field(field):
			frappe.db.set_single_value(doctype, field, value)


def _website_settings():
	_set(
		"Website Settings",
		{
			"app_name": "Lilly",
			"app_logo": LOGO,
			"favicon": FAVICON,
			"splash_image": LOGO,
			"footer_powered": FOOTER,  # replaces the upstream 'Powered by' template
			"copyright": "Lilly",
			"hide_footer_signup": 1,
			"disable_signup": 1,
		},
	)


def _navbar_settings():
	_set("Navbar Settings", {"app_logo": LOGO, "logo_width": 90})
	doc = frappe.get_single("Navbar Settings")
	changed = False
	for row in doc.get("help_dropdown") or []:
		if row.item_label in HELP_LABELS_TO_HIDE and not row.hidden:
			row.hidden = 1
			changed = True
	if not any(r.item_label == "Contact support" for r in doc.get("help_dropdown") or []):
		doc.append(
			"help_dropdown",
			{"item_label": "Contact support", "item_type": "Route", "route": f"mailto:{SUPPORT}", "is_standard": 0},
		)
		changed = True
	if changed:
		doc.flags.ignore_permissions = True
		doc.save()


def _system_settings():
	_set(
		"System Settings",
		{
			"disable_system_update_notification": 1,
			"disable_change_log_notification": 1,
			# drops the 'Sent via ERPNext' default_mail_footer hook content
			"disable_standard_email_footer": 1,
		},
	)


def _email_footer():
	for name in frappe.get_all("Email Account", pluck="name"):
		frappe.db.set_value("Email Account", name, "footer", EMAIL_FOOTER, update_modified=False)


def _desktop_icons():
	if not frappe.db.exists("DocType", "Desktop Icon"):
		return
	for name, values in DESKTOP_ICONS.items():
		if frappe.db.exists("Desktop Icon", name):
			values = dict(values, logo_url=FAVICON)
			frappe.db.set_value("Desktop Icon", name, values, update_modified=False)
