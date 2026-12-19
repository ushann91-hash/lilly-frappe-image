app_name = "lilly_branding"
app_title = "Lilly Branding"
app_publisher = "Lilly"
app_description = "Lilly white-label branding for hr.lilly.lk"
app_license = "mit"

# Logo shown in the desk navbar / app switcher
app_logo_url = "/assets/lilly_branding/images/lilly-wordmark.svg"

# Desk (/app) assets
app_include_css = "/assets/lilly_branding/css/lilly.css"
app_include_js = "/assets/lilly_branding/js/lilly.js"

# Website pages incl. /login and the hrms portal (/hrms)
web_include_css = "/assets/lilly_branding/css/lilly_web.css"

website_context = {
	"favicon": "/assets/lilly_branding/images/lilly-favicon.svg",
	"splash_image": "/assets/lilly_branding/images/lilly-wordmark.svg",
}

boot_session = "lilly_branding.boot.boot_session"

after_install = "lilly_branding.setup.install.after_install"
after_migrate = "lilly_branding.setup.install.after_migrate"
