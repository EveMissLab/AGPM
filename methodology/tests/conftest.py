"""pytest-only adjustment, added in the public edition (2026-12-10).

Some test modules build test methods in a loop and attach them to a TestCase with
setattr(). The loop's plain function (it takes `self`) is also left at module level,
where pytest collects it as a free test and errors with "fixture 'self' not found".
The real tests are the methods on the TestCase; unittest never sees the stray ones.
This hook drops only those stray module-level functions that take `self`.
"""
import inspect


def pytest_collection_modifyitems(config, items):
    keep, dropped = [], []
    for item in items:
        fn = getattr(item, 'function', None)
        if getattr(item, 'cls', None) is None and fn is not None and 'self' in inspect.signature(fn).parameters:
            dropped.append(item)
        else:
            keep.append(item)
    if dropped:
        config.hook.pytest_deselected(items=dropped)
        items[:] = keep
