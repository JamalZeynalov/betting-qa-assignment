# pylint: disable=broad-except
from loguru import logger
from swagger_coverage_py.reporter import CoverageReporter

from qa_core.environment import Environment

BETTING_API_SWAGGER_JSON_PATH = "/api/docs?format=json"


def setup_api_coverage_reports(env: Environment) -> dict:
    """Create required reporters and directories
    to generate API test coverage report based on OpenAPI doc
    """
    betting_api_reporter = CoverageReporter(api_name="betting-api", host=env.api_url)
    betting_api_reporter.cleanup_input_files()

    try:
        betting_api_reporter.setup(path_to_swagger_json=BETTING_API_SWAGGER_JSON_PATH)
    except Exception:
        betting_api_reporter = None
        logger.info("Cannot setup Betting API Coverage Report")

    return {"betting_api_reporter": betting_api_reporter}


def teardown_api_coverage_reports(api_reporters: dict):
    """Generate API test coverage report"""
    betting_api_reporter = api_reporters.get("betting_api_reporter")

    try:
        betting_api_reporter.generate_report()
    except (UnboundLocalError, AttributeError):
        logger.info("Cannot generate Betting API Coverage Report")
