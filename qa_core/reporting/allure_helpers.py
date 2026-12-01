import json
from dataclasses import asdict
from typing import List, Union

import allure

from qa_core.api_models.common import BaseDataclass


def attach_json_to_allure(
    json_content: Union[
        BaseDataclass, List[BaseDataclass], dict, List[dict], bytes, str
    ],
    file_name: str,
):
    try:
        # Handle bytes objects (like request.body)
        if isinstance(json_content, bytes):
            try:
                decoded_content = json_content.decode("utf-8")
                json_content = json.loads(decoded_content) if decoded_content else {}
            except (UnicodeDecodeError, json.JSONDecodeError):
                json_content = json_content.decode("utf-8", errors="replace")

        # Handle string objects that might be JSON
        elif isinstance(json_content, str):
            try:
                json_content = json.loads(json_content)
            except json.JSONDecodeError:
                pass

        json_content = json.dumps(json_content, indent=4)
    except TypeError:
        if isinstance(json_content, list):
            attachment = [asdict(x) for x in json_content]
        else:
            attachment = json_content.dict
        json_content = json.dumps(attachment, indent=4)

    allure.attach(
        json_content,
        name=f"{file_name}.json",
        attachment_type=allure.attachment_type.JSON,
    )


def attach_text_to_allure(text: Union[str, List[str]], file_name: str):
    allure.attach(
        str(text), name=f"{file_name}.txt", attachment_type=allure.attachment_type.TEXT
    )
