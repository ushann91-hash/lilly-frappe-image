"""Boot-time Lilly branding (update-safe: no upstream edits)."""

# App tile labels shown on the desk home / app switcher (keys are the real app names, so apps keep working)
APP_TITLES = {"erpnext": "Lilly Operations", "hrms": "Lilly HR", "frappe": "Lilly Admin"}  # lilly-allow
APP_LOGO = "/assets/lilly_branding/images/lilly-favicon.svg"


def boot_session(bootinfo):
	"""Expose the Lilly brand name to the desk client."""
	bootinfo.lilly_brand = {"name": "Lilly", "suffix": "Lilly Operations"}


def extend_bootinfo(bootinfo):
	"""Relabel the apps-screen tiles. Never raises."""
	try:
		for app in bootinfo.get("app_data") or []:
			name = app.get("app_name")
			if name in APP_TITLES:
				app["app_title"] = APP_TITLES[name]
				app["app_logo_url"] = APP_LOGO
		bootinfo.lilly_app_titles = APP_TITLES
		bootinfo.lilly_app_logo = APP_LOGO
	except Exception:
		pass
