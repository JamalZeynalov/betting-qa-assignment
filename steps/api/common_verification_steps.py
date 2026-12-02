from json import JSONDecodeError

from hamcrest import assert_that, equal_to
from requests import Response

from qa_core.reporting.allure_annotations import decor_then
from qa_core.reporting.allure_helpers import (
    attach_json_to_allure,
    attach_text_to_allure,
)


def _get_response_body(response: Response) -> dict:
    try:
        return response.json()
    except JSONDecodeError as decode_error:
        raise ValueError(
            f"Cannot extract JSON from API response: {response.content}"
        ) from decode_error


@decor_then("API response has status code '{1}'")
def then_api_response_has_status_code(response: Response, expected_code: int):
    try:
        attach_json_to_allure(response.json(), "actual_response")
    except JSONDecodeError:
        attach_text_to_allure(response.text, "actual_response_text")

    assert_that(
        response.status_code,
        equal_to(expected_code),
        f"Response status code {response.status_code} is not equal to expected: {expected_code}",
    )


@decor_then("API Response 'error' node has message: '{1}'")
def then_api_response_error_node_has_expected_message(
    response: Response, expected_message: str
):
    """Verify that the message inside the 'error' node of the API response matches the expected one.

    Intended for responses where the error payload is a dict with an 'error' key,
    e.g. {"error": "invalid_stake_min", "message": "..."}.

    Args:
        response: API response.
        expected_message: The error message expected in the 'error' node.
    """
    actual_error_message = _get_response_body(response).get("error")
    assert_that(
        actual_error_message,
        equal_to(expected_message),
        f"Response 'error' node expected to be '{expected_message}', "
        f"but was actually '{actual_error_message}'",
    )


@decor_then("API Response has error message: '{1}'")
def then_api_response_has_expected_error_message(
    response: Response, expected_message: str
):
    actual_message = _get_response_body(response).get("message")
    assert_that(
        actual_message,
        equal_to(expected_message),
        f"Response error message expected to be '{expected_message}', "
        f"but was actually '{actual_message}'",
    )
