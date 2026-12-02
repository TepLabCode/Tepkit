"""Lazy package exports for groups whose public functions span several modules."""

import sys
from importlib import import_module
from types import ModuleType


class _FunctionPackage(ModuleType):
    def __getattr__(self, name):
        module_name = self._exports.get(name)
        if module_name is None:
            raise AttributeError(f"module {self.__name__!r} has no attribute {name!r}")
        module = import_module("." + module_name, self.__name__)
        value = getattr(module, name) if name in self._functions else module
        setattr(self, name, value)
        return value

    def __setattr__(self, name, value):
        # Importing a submodule normally binds it on its parent. Keep the public
        # function (e.g. vasp.get_band) even if its namesake module is imported first.
        if (
            isinstance(value, ModuleType)
            and self._functions.get(name) == name
            and value.__name__ == f"{self.__name__}.{name}"
        ):
            value = getattr(value, name)
        super().__setattr__(name, value)

    def __dir__(self):
        return sorted(set(super().__dir__()) | set(self.__all__))


def export_functions(package_name, functions):
    package = sys.modules[package_name]
    modules = {name: name for name in functions.values() if not name.startswith("_")}
    package._functions = functions
    package._exports = {**modules, **functions}
    package.__all__ = list(package._exports)
    package.__class__ = _FunctionPackage
