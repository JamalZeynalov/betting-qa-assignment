import os

import pytest

from qa_core.environment import Environment
from utils.swagger.api_coverage import (
    setup_api_coverage_reports,
    teardown_api_coverage_reports,
)

setup_is_done = False


# pylint: disable=unused-argument,global-statement


@pytest.fixture(scope="session", autouse=True)
def setup_swagger_coverage(env: Environment, worker_id: str):
    """Generate Swagger coverage report once per run (also with pytest-xdist)"""
    global setup_is_done
    main_run = not setup_is_done and worker_id in ["gw0", "master"]
    is_enabled = not os.environ.get("API_COVERAGE_REPORTS_DISABLED", False)

    if main_run and is_enabled:
        setup_is_done = True
        coverage_reporters = setup_api_coverage_reports(env)

    yield

    if main_run and is_enabled:
        teardown_api_coverage_reports(coverage_reporters)
