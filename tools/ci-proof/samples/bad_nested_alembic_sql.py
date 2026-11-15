# Deliberately bad sample for tools/ci-proof (never imported). Raw SQL placed in a NESTED alembic/versions folder
# (backend/app/x/alembic/versions/) must still be flagged: only backend/alembic/versions/ is exempt.
from sqlalchemy import text


def query():
    return text("SELECT 1")
