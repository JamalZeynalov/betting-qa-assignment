from qa_core.environment_variables_setup import BASE_URL


class Environment:
    """Settings of the environment under test (read from the .env file)"""

    def __init__(self):
        self.base_url: str = BASE_URL
        self.api_url: str = BASE_URL

    def __repr__(self):
        return f"Environment({self.base_url})"
