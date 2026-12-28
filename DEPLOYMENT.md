# PropTrust public demo runbook

## Verified deployment

[Public demo](https://proptrust-demo.onrender.com/) · [Health](https://proptrust-demo.onrender.com/health) · [Render service](https://dashboard.render.com/web/srv-dcotpccipgvc738q193g) · [Blueprint](https://dashboard.render.com/blueprint/exs-dcotooivcj2c739o1150)

Render built and deployed [b471733](https://github.com/mrudulajethe/proptrust-intern-build/commit/b4717330d52a14a5f47aac9de0ee73b88ad57057) from the private main branch. Both resources used the free plan in Oregon. The web service has automatic code deploys off. Blueprint configuration sync is on. PostgreSQL 18 was available and the Blueprint reported in_sync. Render reports free database expiry at 2027-01-27 03:50 UTC.

| Render deployment | Live at (UTC) | Observation |
|---|---|---|
| dep-dcotpckipgvc738q1a10 | 2026-12-28 03:51:48 | Initial Blueprint sync. Public health check and import succeeded. |
| dep-dcotqd6c6qcc739ehgrg | 2026-12-28 03:53:46 | Same commit redeployed. Health, recorded decision and CSV comparison passed. |

The live HTTP smoke script uploaded the original CSV without date confirmation and verified 187 input rows, 182 affected rows, 30 duplicate groups, 188 of 400 findings resolved, 88 pending and 32 ready. It opened R0047, set bedrooms to 3 as a synthetic correction and approved it. New requests confirmed its reason and 87 pending records. The CSV contained 33 properties. After the second deployment reached live, the same client verified the audit reason, approved value and equality of all 33 parsed CSV rows. The script exited successfully. A separate browser session opened the public URL, loaded the sample via the UI and saw the initial totals. Test cookies were not saved. New visitors receive separate workspaces.


## Render setup

1. Sign in to [Render](https://dashboard.render.com/) with the account that should own the demo. Authorize access to the PropTrust GitHub repository only. A private repo works with repository access granted to Render.
2. Select **New → Blueprint**, connect the repo, select branch `main` and the default root file `render.yaml`. Use a workspace without existing resources named `proptrust-demo` or `proptrust-demo-db`. Inspect the planned additions. Cancel if Render proposes modifications to other services or unexpected charges.
3. Select **Deploy Blueprint**. Render provisions a Docker web service and PostgreSQL 18 in Oregon. The Blueprint supplies DATABASE_URL from the database connectionString at runtime. No secrets are required in the repository. Leave the Docker command override blank. The service listens on PORT. The health path is /health.
4. Wait for the database and web service to become healthy. Copy the service's HTTPS onrender.com URL from Render. Verify /health returns HTTP 200 and JSON with status ok. Use the same HTTPS hostname for every step. Code auto-deploys are off. Use **Manual Deploy → Deploy latest commit** to release a new commit.
5. Complete the smoke test below and record the public URL, deployed commit, restart event, timing and result. Do not submit a local address as the live URL.

The selected free plans are for a short synthetic assessment. [Render's free tier](https://render.com/docs/free) allows one active free Postgres instance per workspace, expires it after 30 days, and can spin down idle web services. Choose a workspace with eligible capacity. For longer retention, review costs and upgrade the database before expiry. Never delete the database to restart the application.

See [Blueprint setup](https://render.com/docs/infrastructure-as-code), [configuration reference](https://render.com/docs/blueprint-spec) and [restart instructions](https://render.com/docs/deploys).

## Reproducible build and start

The Dockerfile pins the Python 3.12 Debian image by digest and the 22 Linux x86-64 wheels by version and SHA-256. The development dependency ranges are separate. Rebuild the lock and update hashes deliberately for dependency upgrades. The service runs under UID 10001. The bundled CSV is read-only input. All uploads, derived data, decisions, and audits live in PostgreSQL. The app never needs a persistent local volume. The multipart library may briefly spool incoming files to ephemeral storage.

```sh
docker build --platform linux/amd64 -t proptrust-demo .
# For an HTTPS ingress. DATABASE_URL must already be injected by a secret manager.
docker run --rm --platform linux/amd64 -p 127.0.0.1:8000:8000 -e DATABASE_URL -e PORT=8000 proptrust-demo
```

The container's effective start command is

```sh
exec python -m uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}" --no-access-log
```

Use the local setup in README for plain HTTP development. Production cookies require HTTPS. Only the health endpoint can be meaningfully tested on a plain HTTP connection to this container without retaining a workspace.

| Setting | Source and behavior |
|---|---|
| DATABASE_URL | Render database reference. Use the provider's private PostgreSQL URL with a dedicated role. Never paste the value into chat, a shell command, source files or build arguments. No external database IPs are allowed by the Blueprint. |
| APP_ENV | production. Ignores local dotenv files and rejects missing, socket or ordinary local-loopback database URLs. |
| SECURE_COOKIE | true. Production always sends Secure, HttpOnly and SameSite Strict. |
| SYNTHETIC_ONLY | true. The form accepts the byte-identical supplied messy-properties.csv or its sample button. Other uploads are refused before database storage. Keep this enabled in public. |
| MAX_BYTES, MAX_ROWS | 1048576 and 5000 in the Blueprint. |
| PORT | Supplied by Render. The image defaults to 8000. |
| TEST_DATABASE_URL | Local tests only. Do not provision on the web service. |

## Database safety

Use a dedicated empty database with schema creation and trigger privileges. Startup uses a transaction, an advisory lock and a 15-second lock timeout. Revision 1 creates missing baseline tables and evidence triggers, or adopts the matching earlier unversioned layout. Subsequent starts verify the known revision, table column names and enabled protection triggers. They do not reseed, truncate or recreate user data. Unknown revisions or missing expected columns stop startup. This is a baseline initializer, not a general migration engine. It does not verify every index, type or constraint.

For future schema changes, back up the database and test a versioned forward migration on a disposable clone. Add an explicit compatible revision step under the same lock and advance the marker only after validation. Never edit the marker to bypass a failure. If startup fails, inspect the service logs and database permissions without printing credentials. Roll back code only to a compatible revision.

## Live smoke test

Run the following from the project with the development dependencies installed. It creates one synthetic batch, leaves the date convention unchecked, and uses an in-memory cookie jar. Leave it running while restarting the web service. Do not run with Python optimization enabled.

```sh
python scripts/smoke.py https://YOUR-ACTUAL-HOST.onrender.com
```

For a browser walkthrough, use a fresh browser workspace and verify the same sequence independently.

1. Open the HTTPS root and check the public-demo banner.
2. Load the sample with both checkboxes clear.
3. Expect 187 original rows, 182 affected, 30 duplicate groups, 188 of 400 initial findings corrected, 88 pending and 32 exportable. These are fixture assertions, not application constants.
4. Find R0047 under Review queue. Confirm missing bedrooms and inspect the original row.
5. Enter 3 bedrooms as a fictional test correction, enter an explicit test reason, and approve.
6. Refresh the clean record. Verify the reason and selected value in audit history.
7. Download CSV. Expect 33 data rows, including R0047 with beds 3 and status approved. Expect 87 pending.
8. In Render select **Manual Deploy → Restart service** for the web service only. Wait for a new startup event and a healthy endpoint. Refresh the original workspace and check audit history and export again. If using the script, press Enter after confirming the restart. It compares all parsed CSV rows across requests. The script cannot independently prove the hosting platform restarted.

## Public demo limitations

No sign-in or verified reviewer identity. Anyone with the workspace cookie can act in that workspace. Cookies expire after 30 days. Losing a cookie loses browser access without erasing data. The app has no automatic database retention cleanup, per-user quotas or built-in rate limiting. Public visitors can create batches and enter free-text corrections and reasons. The CSV restriction cannot guarantee that humans enter only fictional values. Do not enter personal or real property data. Limit exposure to the evaluation window, monitor resource usage and remove access afterward. No production privacy or availability guarantee is implied.
