#!/usr/bin/env bash
# Provisions a dedicated Postgres role + database for this app on the VPS's
# existing Postgres 17 cluster (see docs/project-plan.md Sprint 3 and
# docs/security/secrets.md), and writes the resulting connection string to a
# root-only env file outside the git repo.
#
# Requires root (creates a Postgres role, writes a root-owned file). The
# password is generated here and never printed or logged.
#
# This script deliberately does NOT touch the systemd unit or restart the
# live service — see the printed next steps, which are a separate, explicit
# action for whoever runs this to take when they're ready for the restart.
#
# Usage: sudo bash scripts/provision_postgres.sh

set -euo pipefail

DB_NAME="goatspathwoollenmills"
DB_USER="goatspathwoollenmills"
ENV_FILE="/etc/goatspathwoollenmills.env"
SERVICE_UNIT="/etc/systemd/system/goatspathwoollenmills.service"

if [ "$(id -u)" -ne 0 ]; then
  echo "Run this with sudo (it needs to create a Postgres role and a root-owned env file)." >&2
  exit 1
fi

PASSWORD="$(openssl rand -base64 24)"

sudo -u postgres psql -v ON_ERROR_STOP=1 <<SQL
DO
\$\$
BEGIN
   IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = '${DB_USER}') THEN
      CREATE ROLE ${DB_USER} LOGIN PASSWORD '${PASSWORD}';
   ELSE
      ALTER ROLE ${DB_USER} PASSWORD '${PASSWORD}';
   END IF;
END
\$\$;
SQL

sudo -u postgres psql -v ON_ERROR_STOP=1 -tc "SELECT 1 FROM pg_database WHERE datname = '${DB_NAME}'" | grep -q 1 || \
  sudo -u postgres createdb -O "${DB_USER}" "${DB_NAME}"

umask 077
cat > "${ENV_FILE}" <<EOF
DATABASE_URL=postgresql+psycopg2://${DB_USER}:${PASSWORD}@localhost:5432/${DB_NAME}
EOF
chown root:root "${ENV_FILE}"
chmod 600 "${ENV_FILE}"

echo "Role '${DB_USER}' and database '${DB_NAME}' are ready."
echo "Wrote ${ENV_FILE} (mode 600, root-owned). The password was not printed or logged."
echo
echo "Not done by this script — do these deliberately, when ready for a restart:"
echo "  1. Add 'EnvironmentFile=${ENV_FILE}' under [Service] in ${SERVICE_UNIT}"
echo "  2. sudo systemctl daemon-reload"
echo "  3. sudo systemctl restart goatspathwoollenmills"
echo "  4. From the app's venv, with the same env file sourced:"
echo "       set -a; source ${ENV_FILE}; set +a"
echo "       FLASK_APP=app flask db upgrade"
echo "       python scripts/seed_db.py"
