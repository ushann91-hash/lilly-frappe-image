/* Lilly branding for the HRMS Vue portal (/hrms), including its login page. */
(function () {
	var SUPPORT = "support@lilly.lk";
	var VENDOR = /Frappe HR/g; // lilly-allow
	var busy = false;

	function walk() {
		busy = true;
		var w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
		var n;
		while ((n = w.nextNode())) {
			if (VENDOR.test(n.nodeValue)) {
				VENDOR.lastIndex = 0;
				n.nodeValue = n.nodeValue.replace(/Login to Frappe HR/g, "Sign in to Lilly").replace(VENDOR, "Lilly"); // lilly-allow
			}
			VENDOR.lastIndex = 0;
		}
		var title = Array.from(document.querySelectorAll("div")).find(function (d) {
			return d.children.length === 0 && /^Sign in to Lilly$/.test(d.textContent.trim());
		});
		if (title) {
			var box = title.parentElement;
			var svg = box && box.querySelector("svg");
			if (svg) {
				var logo = document.createElement("span");
				logo.className = "lilly-logo";
				logo.setAttribute("role", "img");
				logo.setAttribute("aria-label", "Lilly");
				svg.replaceWith(logo);
			}
			var root = document.querySelector("form") ? document.querySelector("form").parentElement : null;
			if (root && !document.querySelector(".lilly-support")) {
				var p = document.createElement("p");
				p.className = "lilly-support";
				p.innerHTML = 'Need help? Contact <a href="mailto:' + SUPPORT + '">' + SUPPORT + "</a>";
				root.appendChild(p);
			}
		}
		document.title = document.title.replace(VENDOR, "Lilly"); // lilly-allow
		VENDOR.lastIndex = 0;
		busy = false;
	}

	function start() {
		walk();
		new MutationObserver(function () { if (!busy) requestAnimationFrame(walk); }).observe(document.body, { childList: true, subtree: true });
	}
	if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
	else start();
})();
