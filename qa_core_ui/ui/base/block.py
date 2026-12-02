from abc import ABCMeta
from typing import Type, TypeVar

from qa_core.helpers.common.wait_time import DEFAULT_TIMEOUT
from qa_core_ui.ui.elements.html_element import HtmlElement

# pylint: disable=too-many-arguments

ElementType = TypeVar("ElementType", bound=HtmlElement)


class BaseBlock(HtmlElement, metaclass=ABCMeta):
    """The base abstract class from which every block of HTML elements must inherit.
    Also, complex elements that contain HtmlElements (e.g. filters, selectors)
    must inherit this class.
    """

    def _find_html_element(
        self,
        xpath: str,
        timeout: int = DEFAULT_TIMEOUT,
        element_class: Type[ElementType] = HtmlElement,
        highlight: bool = True,
        visible: bool = True,
    ) -> ElementType:
        """Find element or a block by XPATH and cast it to specified class

        The search is scoped to the block:
        - "//..." locators are appended to the full XPATH of the block;
        - "./..." locators are searched relative to the block WebElement.

        The full XPATH is searched from the page root, not from the block WebElement,
        so the lookup does not fail with StaleElementReferenceException
        when the block is re-rendered after it was found.

        :param xpath:
            Locator value (e.g. "//input[@type='text']")
        :param timeout:
            Time to wait until element is displayed
        :param element_class:
            Custom HtmlElement class (e.g. TextField, another block, etc.)
            to convert the found element to
        :param highlight:
            Set this to False if you need to avoid highlighting for this element
        :param visible:
            Defines if the element is expected to be visible
            Set it to False if you need to find 'input' element which is not visible

        :return: the found HtmlElement (or simple element) object
        """
        if xpath.startswith("./"):
            element_full_xpath = xpath
            root = self
        else:
            element_full_xpath = self._full_xpath + xpath
            root = None  # search from the page root by the full XPATH

        web_element = self._wait.find_element(
            element_full_xpath, timeout, visible=visible, root=root
        )

        # noinspection PyCallingNonCallable
        element = element_class(web_element)

        if highlight:
            element.highlight()

        element._full_xpath = element_full_xpath

        return element
