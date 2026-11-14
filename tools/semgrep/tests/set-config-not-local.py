# Test cases for the rule set-config-not-local (W1-S0-09). Not application code; never run.


def bad():
    # ruleid: set-config-not-local
    a = "SELECT set_config('app.society_id', :id, false)"
    # ruleid: set-config-not-local
    b = "SELECT set_config('app.society_id', :id, 'f')"
    # ruleid: set-config-not-local
    c = "SELECT set_config('app.x', current_setting('app.y'), false)"
    # ruleid: set-config-not-local
    d = "SELECT SET_CONFIG('app.society_id', :id, FALSE)"
    return a, b, c, d


def good():
    # ok: set-config-not-local
    a = "SELECT set_config('app.society_id', :id, true)"
    # ok: set-config-not-local
    b = "SELECT set_config('app.x', current_setting('app.y'), true)"
    return a, b
