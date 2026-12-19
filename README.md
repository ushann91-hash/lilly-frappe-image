# lilly-frappe-image (branch `branding-v16`)

Image build for hr.lilly.lk: Frappe v16.67.1 + ERPNext v16.64.0 + HRMS v16.61.0 + **`lilly_branding`** (this repo root is the app).

- `lilly_branding/` : Frappe app (CSS/JS, boot hook, install-time settings). Code and brand assets only. No secrets, no customer data.
- `apps.json` : apps baked into the image (this app is installed from this repo, branch `branding-v16`).
- `.github/workflows/build.yml` : builds and pushes `ghcr.io/<owner>/lilly-frappe:v16-lilly-<date>`. Build only, no deploy.

Rollback image: `ghcr.io/ushann91-hash/lilly-frappe:v16-20261219` (branch `v16`, untouched).

Licence notes: Frappe and ERPNext are GPL-3.0 and HRMS is GPL-3.0; keep their notices. Frappe, ERPNext and HRMS names are trademarks of their owners and are not claimed by Lilly.
