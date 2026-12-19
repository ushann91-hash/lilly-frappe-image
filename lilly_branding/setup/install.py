"""Idempotent install-time branding. Safe to re-run on every migrate.

Only touches presentation settings. Each step is isolated so one failing
setting never blocks install/migrate.
"""

import frappe

LOGO = "/assets/lilly_branding/images/lilly-wordmark.svg"
FAVICON = "/assets/lilly_branding/images/lilly-favicon.svg"
FOOTER = "Lilly Operations. Built on open-source Frappe, ERPNext and HRMS."

# Help-menu entries that point at upstream vendor sites
HIDE_HELP_LABELS = {
	"About",
	"Documentation",
	"User Forum",
	"Report an Issue",
	"Frappe Support",
	"Frappe School",
}


def after_install():
	apply_branding()


def after_migrate():
	apply_branding()


def _safe(step):
	try:
		step()
	except Exception:
		frappe.log_error(title=f"lilly_branding: {step.__name__} failed")


def apply_branding():
	for step in (_website_settings, _navbar_settings, _system_settings):
		_safe(step)
	frappe.db.commit()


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
			"footer_powered": FOOTER,
			"hide_footer_signup": 1,
			"disable_signup": 1,
		},
	)


def _navbar_settings():
	_set("Navbar Settings", {"app_logo": LOGO, "logo_width": 90})
	doc = frappe.get_single("Navbar Settings")
	changed = False
	for row in doc.get("help_dropdown") or []:
		if row.item_label in HIDE_HELP_LABELS and not row.hidden:
			row.hidden = 1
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
		},
	)
