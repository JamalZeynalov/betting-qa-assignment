from contextlib import suppress

import allure
from pytest_check import check_log

"""Base decorators. Can be used like:

with then('step name'):
    with step('step name'):
        pass
    pass

"""


def step(title, bdd_keyword=""):
    step_title = f"{bdd_keyword} {title}" if bdd_keyword else title

    return allure.step(step_title)


def given(title):
    return step(title, "Given")


def when(title):
    return step(title, "When")


def then(title):
    return step(title, "Then")


"""To be used as decorators for steps functions (instead of @allure.step ).
Step title placeholders are positional only: "{0}", "{1.home_team}" etc.

Examples:
-----------------------

@decor_when("User selects '{2}' odds for '{1.homeTeam}' match")
def when_user_selects_odds(app: Betting, match: MatchResponse, outcome: str):
    ...

-----------------------
"""


def decor_given(title):
    def actual_decorator(func):
        def wrapper(*args, **kwargs):
            with given(title.format(*args)):
                return_value = func(*args, **kwargs)

            return return_value

        return wrapper

    return actual_decorator


def decor_when(title):
    def actual_decorator(func):
        def wrapper(*args, **kwargs):
            with when(title.format(*args)):
                return_value = func(*args, **kwargs)

            return return_value

        return wrapper

    return actual_decorator


class SoftCheckFailures(AssertionError):
    """Raised by decor_then to mark an Allure step as failed after failed soft checks.

    pytest-check soft checks (check.equal, check.is_in, ...) don't raise, so Allure would show
    the step as passed. decor_then raises this error inside the step and suppresses it right away:
    - it is a separate type, so only this error is suppressed, while real errors of the step
      (e.g. a hard assert_that) still fail the test;
    - it inherits AssertionError, because Allure marks a step as "failed" only for
      AssertionError ("broken" for other exceptions).
    """


def decor_then(title):
    """Soft check failures (pytest-check) inside the step mark the Allure step as failed.
    The test still continues: pytest-check has already recorded the failures.
    See SoftCheckFailures.
    """

    def actual_decorator(func):
        def wrapper(*args, **kwargs):
            failures_before = len(check_log.get_failures())
            return_value = None

            with suppress(SoftCheckFailures), then(title.format(*args)):
                return_value = func(*args, **kwargs)
                step_failures = check_log.get_failures()[failures_before:]
                if step_failures:
                    raise SoftCheckFailures("\n".join(step_failures))

            return return_value

        return wrapper

    return actual_decorator


"""Use when you don't need to perform actions but want to see an additional allure step.

Example:
    empty_step(f"Match: '{match.homeTeam} vs {match.awayTeam}'")
"""


def empty_step(title):
    with step(title):
        ...


def application(app_name):
    return allure.label("application", app_name)


def endpoint(api_endpoint: str):
    return allure.label("endpoint", api_endpoint)


def automated_by(automation_engineer: str):
    return allure.label("automated_by", automation_engineer)
