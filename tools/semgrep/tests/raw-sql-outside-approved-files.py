# Test cases for the rule raw-sql-outside-approved-files (W1-S0-09). Not application code; never run.
import sqlalchemy
from sqlalchemy import select, text


async def bad(session, conn, cursor, x):
    # ruleid: raw-sql-outside-approved-files
    await session.execute("SELECT 1")
    # ruleid: raw-sql-outside-approved-files
    await session.execute(f"SELECT {x}")
    # ruleid: raw-sql-outside-approved-files
    await session.execute("SELECT %s" % x)
    # ruleid: raw-sql-outside-approved-files
    await session.execute("SELECT {}".format(x))
    # ruleid: raw-sql-outside-approved-files
    await session.execute(text("SELECT 1"))
    # ruleid: raw-sql-outside-approved-files
    stmt = sqlalchemy.text("SELECT 2")
    # ruleid: raw-sql-outside-approved-files
    await conn.exec_driver_sql("SELECT 3")
    # ruleid: raw-sql-outside-approved-files
    cursor.execute("SELECT 4")


async def good(session, User, stmt):
    # ok: raw-sql-outside-approved-files
    await session.execute(select(User))
    # ok: raw-sql-outside-approved-files
    await session.execute(stmt, {"a": 1})
    # ok: raw-sql-outside-approved-files
    session.add(User())
