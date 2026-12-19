# lilly-frappe-image / branding-v16

Lilly white-label app (`lilly_branding`) layered on Frappe v16 + ERPNext + HRMS. Code and assets only, no secrets, no customer data.

- Image: `ghcr.io/ushann91-hash/lilly-frappe:v16-lilly-<YYYYMMDD>` (candidate tag `...-<sha>` is promoted only after the branding guard passes).
- Rollback image: `ghcr.io/ushann91-hash/lilly-frappe:v16-20261219`.
- Support contact shown everywhere: support@lilly.lk

## How branding stays update-safe
Nothing upstream is patched. Lilly branding lives in four layers:
1. **Assets/hooks**: `app_include_css/js`, `web_include_*`, `app_logo_url`, `website_context`.
2. **`overrides.after_request`**: rewrites `<title>`, theme-color, manifest, apple-touch-icon and generator meta of served HTML, and injects the portal theme into `/hrms`.
3. **`setup/install.py` + `setup/business.py` on `after_install` and every `after_migrate`**: Website Settings, Navbar Settings (help menu), System Settings (update notices off, standard email footer off), Email Account footer, Desktop Icon labels (Lilly Operations / Lilly HR / Lilly Admin), roles, custom fields, Letter Head, print formats, number cards, workspaces. Idempotent, each step isolated in a savepoint.
4. **Doctypes**: Measurement Sheet and Measurement Photo ship as standard JSON.

## Upgrading Frappe without losing Lilly branding (checklist)
1. Branch from `branding-v16`; change only the Frappe/ERPNext/HRMS tags in `apps.json` and `FRAPPE_BRANCH` in `.github/workflows/build.yml`.
2. Push. CI builds the image and runs `scripts/check_branding.py` inside it. If it fails with `override target CHANGED/MISSING`, upstream moved something we override: open the listed file, adapt `overrides.py`, `install.py` or the CSS selectors, update the vector in `check_branding.py`.
3. Back up the site before deploying. Swap only the image tag in Dokploy.
4. After `bench migrate` check: login page (split screen, support line), `/hrms/login` (Lilly logo, no Frappe HR text), desk tab title, Help menu (only Contact support), About dialog, desktop tiles, email footer on a test email, print preview with letter head, `/hrms` manifest name `Lilly Team`.
5. If a desk class changed, update selectors in `lilly.css`. The v16 tokens used are `--bg-color`, `--fg-color`, `--control-bg`, `--surface-sidebar`, `--sidebar-select-color`, `--btn-primary`, and the `.es-button` `--bt-solid-*` variables.
6. Do not edit upstream source. If unavoidable, patch in the Containerfile with a build-time check that fails when the target text changed.

## Licences
Frappe (MIT), ERPNext (GPLv3), HRMS (GPLv3). Licence files stay in the image; a small attribution line lives in the About dialog.
