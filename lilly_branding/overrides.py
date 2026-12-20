"""Response rewriting so branding survives Frappe/ERPNext/HRMS upgrades.

Never raises: a failure here must not break a request.
"""

import re

SUPPORT = "support@lilly.lk"
ASSETS = "/assets/lilly_branding"

_TITLE = re.compile(r"(<title[^>]*>)(.*?)(</title>)", re.I | re.S)
_VENDOR = re.compile(r"Frappe HR|ERPNext|Frappe")  # lilly-allow
_APPLE_TITLE = re.compile(r'(<meta[^>]+name=["\']apple-mobile-web-app-title["\'][^>]+content=["\'])[^"\']*', re.I)
_APPLE_TITLE2 = re.compile(r'(<meta[^>]+content=["\'])[^"\']*(["\'][^>]+name=["\']apple-mobile-web-app-title)', re.I)
_THEME = re.compile(r'(<meta[^>]+name=["\']theme-color["\'][^>]+content=["\'])[^"\']*', re.I)
_MANIFEST = re.compile(r'(<link[^>]+rel=["\']manifest["\'][^>]+href=["\'])[^"\']*', re.I)
_APPLE_ICON = re.compile(r'(<link[^>]+rel=["\']apple-touch-icon["\'][^>]*href=["\'])[^"\']*', re.I)
_ICON = re.compile(r'(<link[^>]+rel=["\'](?:shortcut )?icon["\'][^>]*href=["\'])[^"\']*', re.I)
_BUILT_ON = re.compile(r"<!--\s*Built on Frappe[^>]*-->\s*")  # lilly-allow
_GENERATOR = re.compile(r'(<meta[^>]+name=["\']generator["\'][^>]+content=["\'])[^"\']*', re.I)


def rewrite(html: str, path: str) -> str:
	is_portal = path == "/hrms" or path.startswith("/hrms/")

	def title(m):
		text = _VENDOR.sub("Lilly", m.group(2))
		return m.group(1) + text + m.group(3)

	html = _TITLE.sub(title, html, count=1)
	html = _APPLE_TITLE.sub(r"\1Lilly Team", html)
	html = _APPLE_TITLE2.sub(r"\1Lilly Team\2", html)
	html = _THEME.sub(r"\g<1>#9C4A55", html)
	html = _MANIFEST.sub(r"\g<1>" + ASSETS + "/manifest/manifest.json", html)
	html = _APPLE_ICON.sub(r"\g<1>" + ASSETS + "/images/icon-180.png", html)
	html = _GENERATOR.sub(r"\1Lilly", html)
	html = _BUILT_ON.sub("", html)
	if is_portal:
		html = _ICON.sub(r"\g<1>" + ASSETS + "/images/lilly-favicon.svg", html)
		inject = (
			f'<link rel="stylesheet" href="{ASSETS}/css/lilly_portal.css">'
			f'<script src="{ASSETS}/js/lilly_portal.js" defer></script>'
		)
		if "lilly_portal.css" not in html:
			html = html.replace("</head>", inject + "</head>", 1)
	return html


def after_request(response=None, request=None):
	try:
		if response is None or request is None:
			return
		if response.status_code != 200 or response.mimetype != "text/html":
			return
		if response.direct_passthrough or response.is_streamed:
			return
		if response.headers.get("Content-Encoding", "identity").strip().lower() != "identity":
			return
		html = response.get_data(as_text=True)
		if "<head" not in html:
			return
		out = rewrite(html, request.path or "")
		if out != html:
			response.set_data(out)
	except Exception:
		return
