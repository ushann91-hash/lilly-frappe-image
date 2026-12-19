"""Branding guard, run INSIDE the built image (stdlib only). Fails the build loudly.

1. Every upstream file/pattern our overrides depend on must still exist (catches upstream moves/renames).
2. Lilly's shipped presentation files (css, html, svg, manifest, doctypes, business setup) must not contain vendor branding.
   Files that must NAME vendors to match/replace them (overrides, install, lilly*.js) are exempt.
3. Our override assets must be present in the image.
"""

import os
import re
import sys

BENCH = os.environ.get("BENCH_PATH", "/home/frappe/frappe-bench")
APPS = os.path.join(BENCH, "apps")

VECTORS = [
	("erpnext/erpnext/templates/includes/footer/footer_powered.html", r"ERPNext"),
	("erpnext/erpnext/hooks.py", r"default_mail_footer"),
	("frappe/frappe/templates/emails/email_footer.html", r"default_mail_footer"),
	("frappe/frappe/email/email_body.py", r"disable_standard_email_footer"),
	("frappe/frappe/public/js/frappe/ui/toolbar/about.js", r"frappe\.ui\.misc\.about\s*="),
	("frappe/frappe/core/doctype/navbar_settings/navbar_settings.json", r"help_dropdown"),
	("frappe/frappe/app.py", r"after_request"),
	("frappe/frappe/desktop_icon/framework.json", r'"label": "Framework"'),
	("erpnext/erpnext/desktop_icon/erpnext.json", r'"name": "ERPNext"'),
	("hrms/hrms/desktop_icon/frappe_hr.json", r'"name": "Frappe HR"'),
	("hrms/hrms/www/hrms.py", r"def get_context"),
	("hrms/frontend/src/views/Login.vue", r"Login to Frappe HR"),
]

OWN = os.path.join(APPS, "lilly_branding")
REQUIRED_OWN = [
	"lilly_branding/public/css/lilly.css", "lilly_branding/public/css/lilly_web.css", "lilly_branding/public/css/lilly_portal.css",
	"lilly_branding/public/js/lilly.js", "lilly_branding/public/js/lilly_web.js", "lilly_branding/public/js/lilly_portal.js",
	"lilly_branding/public/images/lilly-wordmark.svg", "lilly_branding/public/images/icon-180.png",
	"lilly_branding/public/images/icon-512.png", "lilly_branding/public/manifest/manifest.json",
	"lilly_branding/overrides.py", "lilly_branding/setup/install.py",
]
EXEMPT = {"overrides.py", "setup/install.py", "public/js/lilly.js", "public/js/lilly_portal.js", "public/js/lilly_web.js"}
FORBIDDEN = re.compile(r"frappe\.io|erpnext\.com|frappehr|Frappe HR|ERPNext|Powered by|Frappe Technologies|Sent via", re.I)


def main():
	fails = []
	for rel, pat in VECTORS:
		p = os.path.join(APPS, rel)
		if not os.path.exists(p):
			fails.append(f"override target MISSING upstream: {rel}")
			continue
		with open(p, encoding="utf-8", errors="replace") as f:
			if not re.search(pat, f.read()):
				fails.append(f"override target CHANGED upstream: {rel} (no match for {pat})")
	for rel in REQUIRED_OWN:
		if not os.path.exists(os.path.join(OWN, rel)):
			fails.append(f"missing Lilly asset: {rel}")
	base = os.path.join(OWN, "lilly_branding")
	for root, _dirs, files in os.walk(base):
		for name in files:
			path = os.path.join(root, name)
			rel = os.path.relpath(path, base).replace(os.sep, "/")
			if rel in EXEMPT or not name.endswith((".py", ".js", ".css", ".html", ".json", ".svg")):
				continue
			with open(path, encoding="utf-8", errors="replace") as f:
				for i, line in enumerate(f, 1):
					if FORBIDDEN.search(line) and "lilly-allow" not in line:
						fails.append(f"vendor branding in Lilly file {rel}:{i}: {line.strip()[:100]}")
	if fails:
		print("BRANDING CHECK FAILED")
		for m in fails:
			print(" -", m)
		sys.exit(1)
	print(f"branding check OK ({len(VECTORS)} upstream targets, {len(REQUIRED_OWN)} Lilly assets)")


if __name__ == "__main__":
	main()
