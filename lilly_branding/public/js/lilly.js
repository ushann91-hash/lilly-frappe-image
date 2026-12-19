// Lilly desk branding. Presentation only; no data access.
(function () {
	const BRAND = "Lilly";

	function fixTitle() {
		const t = document.title || "";
		const n = t.replace(/\b(Frappe|ERPNext|Frappe HR|HRMS)\b/g, BRAND);
		if (n !== t) document.title = n;
	}

	function init() {
		fixTitle();
		const el = document.querySelector("head > title");
		if (el) new MutationObserver(fixTitle).observe(el, { childList: true });
	}

	if (document.readyState === "loading") {
		document.addEventListener("DOMContentLoaded", init);
	} else {
		init();
	}
})();
