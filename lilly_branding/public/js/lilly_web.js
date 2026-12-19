/* Lilly web/login helper: welcome text and support contact. */
(function () {
	var SUPPORT = "support@lilly.lk";
	function supportLine() {
		var p = document.createElement("p");
		p.className = "lilly-support";
		p.innerHTML = 'Need help? Contact <a href="mailto:' + SUPPORT + '">' + SUPPORT + "</a>";
		return p;
	}
	function run() {
		var body = document.body;
		if (!body) return;
		var host = document.querySelector(".page-content-wrapper main, main.container, .page-content-wrapper") || body;
		if (body.getAttribute("data-path") === "login") {
			var h = document.querySelector(".for-login .page-card-head h4");
			if (h && !document.querySelector(".lilly-sub")) {
				h.textContent = "Welcome back";
				var sub = document.createElement("p");
				sub.className = "lilly-sub";
				sub.textContent = "Sign in to the Lilly team workspace.";
				h.parentNode.insertBefore(sub, h.nextSibling);
			}
		}
		var isError = /not found|error|permission|forbidden/i.test(document.title) || document.querySelector(".error-page");
		if ((body.getAttribute("data-path") === "login" || isError) && !document.querySelector(".lilly-support")) {
			host.appendChild(supportLine());
		}
	}
	if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", run);
	else run();
})();
