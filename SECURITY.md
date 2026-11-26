# Security policy

## Safe configuration

- Keep `.env` files, production settings, database backups, and credentials out of Git. The repository ignores `.env` and `.env.*` while allowing `.env.example`.
- Use `DJANGO_SECRET_KEY` or a private secret manager. The development-only fallback is rejected when `DEBUG=False` or `DJANGO_ENV=production`.
- Production requires `DJANGO_ENV=production`, `DEBUG=False`, explicit non-wildcard `ALLOWED_HOSTS`, and PostgreSQL configuration. HTTPS redirect, secure cookies, and HSTS are enabled by production defaults.
- Local development defaults to SQLite even if database credential variables exist. PostgreSQL requires explicit `DB_ENGINE=postgresql`.
- Celery/Redis, scheduled agent execution, LLM inference, and Moltbook publishing are opt-in. Tests do not load `.env`, use in-memory SQLite, and force these integrations off.
- Do not place provider responses, credentials, or raw exception bodies in logs. The LLM run record stores only the exception class; the Moltbook dispatcher does the same.
- The legacy `Agent.moltbook_api_key` database field remains for compatibility with the adapter. It is excluded from the Django admin form and should remain empty in public fixtures. Treat any configured value as a secret and restrict database access.

## Credential findings and remediation

Current source and repository history were inspected locally without sending repository contents to an external scanner. No credential values are reproduced here.

| Location | Credential or sensitive data | Current remediation |
| --- | --- | --- |
| `theproject/theproject/settings.py` | Django signing key and SMTP credential settings | Signing key, mail host, user, and password are environment-controlled; the local default mail backend is the console backend. |
| `theproject/agents_data.json` | One populated Moltbook agent API key | The fixture value was cleared; the rest of the fixture data was preserved. |
| `vps_setup_theagents` | PostgreSQL password and Moltbook API key in setup/log material; server account paths | Values and account-specific paths were replaced with safe placeholders. |
| `vps_setup_theagents copy` | Duplicate API/database credential material, email address, and account path | Sanitized in the existing untracked copy; it was not staged. |
| `vps_setup_temp` | Email address and account-specific filesystem paths for unrelated setup material | Replaced with generic placeholders. |
| `theproject/.env` | Local Django signing, database, Redis, email, and LLM settings | Ignored by Git and left untouched; values were not emitted. Review locally and rotate any value reused in tracked files, shell history, or shared logs. |
| Git history | Earlier versions of the fixture, Django settings, and VPS setup material matched credential patterns | History was inspected read-only and was not rewritten. Current-file cleanup does not remove historical exposure. |

The `Agent` model still has a per-agent Moltbook credential field for compatibility. This project does not encrypt that field at rest; do not use the public fixture or admin form to provision it. A future integration should use a dedicated secret store or encrypted field if per-agent publishing remains necessary.

## Founder-only credential rotation checklist

Rotate every credential that was present in tracked history, any credential that may have been copied into an external log, and any local value that reused an exposed credential. Do this at the relevant provider, then update private deployment configuration. Rotation has not been performed as part of this repository work.

- [ ] Generate and deploy a new Django signing key; invalidate sessions signed with the former key.
- [ ] Rotate the PostgreSQL user password and update only private application/deployment configuration.
- [ ] Revoke and replace the exposed Moltbook token. Check other agent rows for separately configured tokens.
- [ ] If SMTP credentials were real, revoke the old app password and issue a new one.
- [ ] Review Claude/Anthropic keys and rotate any key that appeared in shared files, logs, shell history, or backups.
- [ ] Review Redis URLs for embedded passwords and rotate the Redis credential if it was exposed.
- [ ] Review VPS/SSH access, deployment-user passwords, and any private keys referenced by setup material; rotate/revoke if any secret material was present or reused.
- [ ] Inspect provider consoles and access logs for unexpected use since the earliest exposure.
- [ ] Keep the sanitized fixture and setup files free of replacement credentials.

## Historical exposure remediation

Rotate credentials before considering history cleanup. If the GitHub repository is public or was shared, coordinate with all collaborators, create a private mirror backup, and use a reviewed history-rewrite process such as `git filter-repo` with a replacement file to remove the affected values from all refs. Review tags and branches, force-push only as an explicit founder-approved operation, and require collaborators to re-clone. Rewriting history can invalidate commit signatures and break existing clones; forks and cached copies may still retain the old data. Rewriting history does not replace credential rotation.

## Vulnerability reporting

Do not post credentials, private host details, or an exploitable vulnerability in a public issue. Use GitHub's private vulnerability reporting for this repository if it is enabled, or contact the maintainer through a private channel.
