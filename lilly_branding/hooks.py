app_name = "lilly_branding"
app_title = "Lilly"
app_publisher = "Lilly"
app_description = "Lilly white-label branding, Lilly doctypes and idempotent business setup"
app_email = "support@lilly.lk"
app_license = "MIT"

app_logo_url = "/assets/lilly_branding/images/lilly-wordmark.svg"

app_include_css = "/assets/lilly_branding/css/lilly.css"
app_include_js = "/assets/lilly_branding/js/lilly.js"
web_include_css = "/assets/lilly_branding/css/lilly_web.css"
web_include_js = "/assets/lilly_branding/js/lilly_web.js"

website_context = {
	"favicon": "/assets/lilly_branding/images/lilly-favicon.svg",
	"splash_image": "/assets/lilly_branding/images/lilly-wordmark.svg",
}

boot_session = "lilly_branding.boot.boot_session"
extend_bootinfo = "lilly_branding.boot.extend_bootinfo"

# Rewrites title/meta/manifest/icons of served HTML (desk, web, /hrms) without touching upstream source.
after_request = ["lilly_branding.overrides.after_request"]

after_install = "lilly_branding.setup.install.after_install"
after_migrate = "lilly_branding.setup.install.after_migrate"
