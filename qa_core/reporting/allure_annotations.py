import allure

# ----   Base decorators ----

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


# ---- To be used as decorators for steps functions (instead of @allure.step ) ----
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


def decor_then(title):
    def actual_decorator(func):
        def wrapper(*args, **kwargs):
            with then(title.format(*args)):
                return_value = func(*args, **kwargs)

            return return_value

        return wrapper

    return actual_decorator


def decor_step(title):
    """Is dedicated to decorate nested steps without BDD Keyword (Given/When/Then)

    Parameters
    ----------
    title: The step title to be displayed in the Allure report
    """

    def actual_decorator(func):
        def wrapper(*args, **kwargs):
            with step(title.format(*args)):
                return_value = func(*args, **kwargs)

            return return_value

        return wrapper

    return actual_decorator


# ---- Only to create informative allure step in the report ----
"""To be used as functions.
Use when you don't need to perform actions but want to see additional allure step in the report

Examples:
-----------------------

def test_user_balance():
    empty_given("User has 125.50 EUR available")
    ...

-----------------------
"""


def empty_step(title):
    with step(title):
        ...


def empty_given(title):
    with given(title):
        ...


def empty_when(title):
    with when(title):
        ...


def empty_then(title):
    with then(title):
        ...


# ------------------- Label annotations ----------
def application(app_name):
    return allure.label("application", app_name)


def endpoint(api_endpoint: str):
    return allure.label("endpoint", api_endpoint)


def automated_by(automation_engineer: str):
    return allure.label("automated_by", automation_engineer)
