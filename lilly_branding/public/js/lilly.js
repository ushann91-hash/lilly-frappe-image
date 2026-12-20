/* Lilly desk behaviour. Loaded via app_include_js; no upstream edits. */
(function () {
	var SUPPORT = "support@lilly.lk";
	var VENDOR = /Frappe HR|ERPNext|Frappe/g; // lilly-allow
	var VENDOR_HREF = /frappe\.io|erpnext\.com|frappehr\.com|frappecloud\.com|github\.com\/frappe/i; // lilly-allow

	// Relabel app tiles (the server boot hook already does app_data; apps_data is built later)
	function fixApps() {
		try {
			var b = window.frappe && frappe.boot; if (!b) return;
			var T = b.lilly_app_titles || {}, L = b.lilly_app_logo;
			((b.apps_data && b.apps_data.apps) || []).forEach(function (a) {
				if (T[a.name]) { a.title = T[a.name]; if (L) a.logo = L; }
			});
			(b.app_data || []).forEach(function (a) {
				if (T[a.app_name]) { a.app_title = T[a.app_name]; if (L) a.app_logo_url = L; }
			});
		} catch (e) {}
	}
	fixApps();

	function fixTitle() {
		var t = document.title;
		if (VENDOR.test(t)) { VENDOR.lastIndex = 0; document.title = t.replace(VENDOR, "Lilly"); }
		VENDOR.lastIndex = 0;
	}
	function fixLinks(root) {
		(root || document).querySelectorAll("a[href]").forEach(function (a) {
			if (VENDOR_HREF.test(a.getAttribute("href"))) {
				a.setAttribute("href", "mailto:" + SUPPORT);
				a.removeAttribute("target");
			}
		});
	}

	var titleEl = document.querySelector("title");
	if (titleEl) new MutationObserver(fixTitle).observe(titleEl, { childList: true });
	fixTitle();
	var pending = false;
	new MutationObserver(function () {
		if (pending) return;
		pending = true;
		requestAnimationFrame(function () { pending = false; fixLinks(); });
	}).observe(document.documentElement, { childList: true, subtree: true });

	// About dialog: Lilly text + support contact + the small licence attribution required by GPL/MIT.
	if (window.frappe && frappe.ui && frappe.ui.misc) {
		frappe.ui.misc.about = function () {
			frappe.msgprint({
				title: "About Lilly",
				message:
					"<p><b>Lilly Operations</b></p>" +
					'<p>Need help? Contact <a href="mailto:' + SUPPORT + '">' + SUPPORT + "</a></p>" +
					'<p class="text-muted small">Built on open-source software (Frappe, ERPNext, HRMS), used under their licences.</p>',
			});
		};
		frappe.help = frappe.help || {};
		frappe.help.help_links = {}; // contextual vendor documentation links
	}
})();
