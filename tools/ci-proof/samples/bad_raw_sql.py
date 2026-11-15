# Deliberately bad sample for tools/ci-proof (never imported). Breaks: raw-sql-outside-approved-files.
from sqlalchemy import text


def query():
    return text("SELECT 1")
