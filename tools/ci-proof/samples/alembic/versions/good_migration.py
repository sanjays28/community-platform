# Good sample for tools/ci-proof (never imported): migrations are the approved place for raw SQL.
from sqlalchemy import text


def upgrade(op):
    op.execute(text("ALTER TABLE t ENABLE ROW LEVEL SECURITY"))
