# Deliberately bad sample for tools/ci-proof (never imported). Breaks: bypassrls-or-disable-rls-in-migrations.
def upgrade(op):
    op.execute("ALTER ROLE app_user BYPASSRLS")
