# lilly-frappe-image / branding-v16

Lilly white-label app (`lilly_branding`) layered on Frappe v16 + ERPNext + HRMS. Code and assets only, no secrets, no customer data.

- Image: `ghcr.io/ushann91-hash/lilly-frappe:v16-lilly-<YYYYMMDD>` (candidate tag `...-<sha>` is promoted only after the branding guard passes).
- Rollback image: `ghcr.io/ushann91-hash/lilly-frappe:v16-20261219`.
- Support contact shown everywhere: support@lilly.lk

## How branding stays update-safe
CI applies `scripts/frappe-login.patch` to the pinned Frappe sign-in template and `scripts/hrms-login.patch` to the pinned HRMS source before rebuilding the staff portal. It accepts both successful Frappe login responses without changing employee access checks and keeps the install prompt on the signed-in Home screen. The build fails if a patch no longer applies. Lilly branding itself lives in four layers:
1. **Assets/hooks**: `app_include_css/js`, `web_include_*`, `app_logo_url`, `website_context`, `extend_bootinfo`.
2. **`overrides.after_request`**: removes the `Built on Frappe` HTML comment, rewrites `<title>`, theme-color, manifest, apple-touch-icon and generator meta of served HTML, and injects the portal theme into `/hrms`.
3. **`setup/install.py` + `setup/business.py` on `after_install` and every `after_migrate`**: Website Settings, Navbar Settings (help menu), System Settings (update notices off, standard email footer off), Email Account footer, Desktop Icon rows, roles, custom fields, Letter Head, print formats, number cards, workspaces. Idempotent, each step isolated in a savepoint.
4. **Doctypes**: Measurement Sheet and Measurement Photo ship as standard JSON.

The desk home tiles (Lilly Operations / Lilly HR / Lilly Admin) are NOT Desktop Icon rows in v16's default Apps mode: they are built from each app's `add_to_apps_screen` hook. They are relabelled by `boot.extend_bootinfo` (server) and `lilly.js` (client); the real app names are unchanged so the apps keep working.

## Upgrading Frappe without losing Lilly branding (checklist)
1. Branch from `branding-v16`; update the Frappe/ERPNext/HRMS refs in `apps.json` and `FRAPPE_BRANCH` in `.github/workflows/build.yml` as needed. Check that the patches in `scripts/` still apply to the pinned sources.
2. Push. CI builds the image and runs `scripts/check_branding.py` inside it. If it fails with `override target CHANGED/MISSING`, upstream moved something we override: open the listed file, adapt `overrides.py`, `install.py` or the CSS selectors, update the vector in `check_branding.py`.
3. Back up the site before deploying. Swap only the image tag in Dokploy. **First deploy of this app on an existing site only:** a new image does not install apps into an existing site, so run once in the backend container: `bench --site hr.lilly.lk install-app lilly_branding && bench --site hr.lilly.lk migrate && bench --site hr.lilly.lk clear-cache`. Later upgrades only need the normal migrate (`after_migrate` re-applies everything).
4. After `bench migrate` check: login page (split screen, support line), `/hrms/login` (Lilly logo, no Frappe HR text), desk tab title, Help menu (only Contact support), About dialog, desktop tiles, email footer on a test email, print preview with letter head, `/hrms` manifest name `Lilly Team`.
5. If a desk class changed, update selectors in `lilly.css`. The v16 tokens used are `--bg-color`, `--fg-color`, `--control-bg`, `--surface-sidebar`, `--sidebar-select-color`, `--btn-primary`, and the `.es-button` `--bt-solid-*` variables.
6. Do not edit upstream source. If unavoidable, patch in the Containerfile with a build-time check that fails when the target text changed.

## Licences
Frappe (MIT), ERPNext (GPLv3), HRMS (GPLv3). Licence files stay in the image; a small attribution line lives in the About dialog.
