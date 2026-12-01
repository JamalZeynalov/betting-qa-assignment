import pytest


def __split_xdist_group_by_user(item):
    """Modify xdist_group marker to ensure proper test distribution across workers.

    Creates unique group names by combining:
    - Original xdist_group (e.g. "spending")
    - User fixture name (if available)

    Tests of the same user and group run on the same worker (one after another),
    tests of different users run in parallel.

    Args:
        item: pytest test item to process
    """
    own_markers = [x.name for x in item.own_markers]
    if "xdist_group" not in own_markers:
        return

    user_fixtures = [x for x in item._fixtureinfo.argnames if x.endswith("_user")]
    if not user_fixtures:
        return

    marker_index = own_markers.index("xdist_group")
    original_xdist_group = item.own_markers[marker_index].args[0]
    new_xdist_group = f"{original_xdist_group}_{user_fixtures[0]}"

    # Replace the original xdist_group marker with the new one
    item.own_markers[marker_index] = pytest.mark.xdist_group(new_xdist_group).mark

    # Rewrite node id to make parallelized tests run in different groups
    original_nodeid = item.nodeid.split("@")[0] if "@" in item.nodeid else item.nodeid
    item._nodeid = f"{original_nodeid}@{new_xdist_group}"


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(items):
    """Pytest hook to modify test items after collection.

    Handles xdist test distribution by splitting xdist groups by user.

    Args:
        items: List of collected test items
    """
    for item in items:
        __split_xdist_group_by_user(item)
