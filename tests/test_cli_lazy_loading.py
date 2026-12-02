import os
import subprocess
import sys
from textwrap import dedent

from typer.testing import CliRunner

from tepkit import PACKAGE_ROOT
from tepkit.cli.typer.app import app
from tepkit.cli.typer.commands_data import builtin_commands_data, builtin_groups_data
from tepkit.cli.typer.utils import AliasGroup


def test_group_options_and_aliases(capsys):
    labels = []

    def group_callback(label: str = ""):
        labels.append(label)

    leaf = {
        "command_names": ["plus", "add"],
        "function_module": "tepkit.functions.custom.example",
        "function_name": "add",
    }
    outer = {
        "group_names": ["g", "group"],
        "kwargs": {"callback": group_callback},
        "sub_groups": [{"group_names": ["s", "sub"], "sub_commands": [leaf]}],
    }
    group = AliasGroup(name="test")
    group.add_children([], [outer])
    group.main(args=["g", "--label", "sub", "s", "plus", "2", "3"], standalone_mode=False)
    assert labels == ["sub"]
    assert "2.0 + 3.0 = 5.0" in capsys.readouterr().out


def test_custom_help_from_source(monkeypatch, tmp_path):
    from tepkit.functions import custom

    module = "tepkit_test_docstrings"
    (tmp_path / (module + ".py")).write_text(dedent('''\
        def plain():
            """Description from the source.

            Only shown in detailed help.
            """

        def dynamic():
            """Original."""

        dynamic.__doc__ = "Description supplied at runtime."
    '''), encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    for name, expected in [("plain", "Description from the source."),
                           ("dynamic", "Description supplied at runtime.")]:
        data = {"command_names": [name], "function_module": module, "function_name": name}
        monkeypatch.setattr(custom, "custom_commands_data", [data])
        result = CliRunner().invoke(app, ["custom", "--help"])
        assert result.exit_code == 0, result.exception
        assert expected in result.output
        assert "Only shown in detailed help." not in result.output
        assert (module in sys.modules) == (name == "dynamic")


def test_builtin_listing_summaries_match_leaf_help():
    root = AliasGroup(name="test")
    root.add_children(builtin_commands_data, builtin_groups_data)

    def check(group):
        for entry in group.commands.values():
            command = entry.command
            if isinstance(command, AliasGroup):
                if command.name != "custom":
                    check(command)
            else:
                assert entry.help == (command.help or "").split("\n\n")[0], entry.name

    check(root)


def test_imports_in_fresh_interpreter():
    # A fresh process catches accidental eager imports even when other tests
    # have already imported numerical libraries or the package's public API.
    script = dedent("""\
        import sys
        from importlib import import_module
        from typer.testing import CliRunner
        from tepkit.cli.typer.app import app

        runner = CliRunner()
        args = ["vasp", "check"]
        sys.argv = ["tepkit", *args]
        assert runner.invoke(app, args).exit_code == 0
        assert "tepkit.cli.typer._command_docs" not in sys.modules
        loaded = set(sys.modules)
        for args in (["-h"], ["vasp", "-h"], ["c01", "poscar", "-h"]):
            sys.argv = ["tepkit", *args]
            result = runner.invoke(app, args)
            assert result.exit_code == 0, result.exception
            assert not any(name.startswith("tepkit.functions.") for name in sys.modules.keys() - loaded)

        for args in (["--log-level", "23", "c01", "check"], ["vasp", "check", "-h"]):
            sys.argv = ["tepkit", *args]
            result = runner.invoke(app, args)
            assert result.exit_code == 0, result.exception
        assert "tepkit.functions.vasp.check_state" in sys.modules
        assert "tepkit.functions.vasp.band_contour" not in sys.modules
        assert not {"pandas", "numpy", "matplotlib"} & sys.modules.keys()

        # Importing a namesake submodule first must preserve the public function.
        leaf = import_module("tepkit.functions.vasp.get_band")
        from tepkit.functions.vasp import get_band
        assert get_band is leaf.get_band
        from tepkit.functions.thirdorder import check_jobs
        assert check_jobs is import_module("tepkit.functions.thirdorder.check").check_jobs
        assert "tepkit.functions.thirdorder.rms" not in sys.modules
    """)
    path = os.pathsep.join([str(PACKAGE_ROOT.parent), os.environ.get("PYTHONPATH", "")])
    subprocess.run(
        [sys.executable, "-c", script],
        env={**os.environ, "PYTHONPATH": path, "PYTHONIOENCODING": "utf-8"},
        check=True,
    )
