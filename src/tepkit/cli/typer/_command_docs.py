"""Read command descriptions for listings without executing the command modules."""

import ast
import sys
from functools import cache
from importlib.machinery import PathFinder
from importlib.util import find_spec

from docstring_parser import parse


@cache
def _source_spec(module):
    parent, _, _ = module.rpartition(".")
    if not parent:
        return find_spec(module)
    # find_spec("parent.child") would execute the parent's __init__.py.
    spec = _source_spec(parent)
    if spec is not None and spec.submodule_search_locations is not None:
        return PathFinder.find_spec(module, spec.submodule_search_locations)
    return None


@cache
def _module_docstrings(module):
    spec = _source_spec(module)
    get_source = getattr(spec.loader, "get_source", None) if spec else None
    source = get_source(module) if get_source else None
    if source is None:
        return {}
    tree = ast.parse(source, filename=spec.origin or module)
    docs = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.decorator_list:
                docs.pop(node.name, None)
            else:
                docs[node.name] = ast.get_docstring(node, clean=False) or ""
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.Expr, ast.Delete)):
            # The module can replace a function or set its __doc__ after definition.
            for ref in ast.walk(node):
                if isinstance(ref, ast.Name):
                    docs.pop(ref.id, None)
    return docs


def command_description(module, function):
    """Return None when the callable's docstring must be obtained at runtime."""
    if sys.flags.optimize >= 2:
        return None
    try:
        doc = _module_docstrings(module).get(function)
    except (ImportError, OSError, SyntaxError, ValueError):
        return None
    if doc is None:
        return None
    return parse(doc).short_description or ""
