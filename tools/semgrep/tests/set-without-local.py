# Test cases for the rule set-without-local (W1-S0-09). Not application code; never run.


def bad():
    # ruleid: set-without-local
    a = "SET app.society_id = '1'"
    # ruleid: set-without-local
    b = "SET search_path TO public"
    # ruleid: set-without-local
    c = "SET SESSION app.user_id = 'x'"
    # ruleid: set-without-local
    d = """
    SET ROLE app_user
    """
    # ruleid: set-without-local
    e = "set app.society_id to '2'"
    return a, b, c, d, e


def good():
    # ok: set-without-local
    a = "SET LOCAL app.society_id = '1'"
    # ok: set-without-local
    b = "UPDATE members SET name = 'x' WHERE id = 1"
    # ok: set-without-local
    c = "set local app.user_id = 'x'"
    # ok: set-without-local
    d = "SET LOCAL ROLE app_user"
    return a, b, c, d
