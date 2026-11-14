# Test cases for the rule bypassrls-or-disable-rls-in-migrations (W1-S0-09). Not application code; never run.
# The rule only applies under an alembic folder; the test file sits in tests/alembic/.


def bad(op):
    # ruleid: bypassrls-or-disable-rls-in-migrations
    op.execute("ALTER ROLE app_user BYPASSRLS")
    # ruleid: bypassrls-or-disable-rls-in-migrations
    op.execute("ALTER TABLE t DISABLE ROW LEVEL SECURITY")
    # ruleid: bypassrls-or-disable-rls-in-migrations
    op.execute("alter table t disable row level security")


def good(op):
    # ok: bypassrls-or-disable-rls-in-migrations
    op.execute("ALTER ROLE app_user NOBYPASSRLS")
    # ok: bypassrls-or-disable-rls-in-migrations
    op.execute("ALTER TABLE t ENABLE ROW LEVEL SECURITY")
    # ok: bypassrls-or-disable-rls-in-migrations
    op.execute("ALTER TABLE t FORCE ROW LEVEL SECURITY")
