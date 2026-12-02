import re
from functools import cached_property, partial
from importlib import import_module

import typer
from typer.core import TyperCommand, TyperGroup
from typer.main import get_command, get_group

from .docstring_to_typer import docstring_to_typer


def adjust_typer():
    from typer import rich_utils

    rich_utils.STYLE_HELPTEXT = ""
    rich_utils.STYLE_OPTIONS_PANEL_BORDER = ""
    rich_utils.STYLE_COMMANDS_PANEL_BORDER = ""
    rich_utils.STYLE_OPTION_DEFAULT = "bright_black"


class _StyledHelp:
    def format_help(self, ctx, formatter):
        adjust_typer()
        return super().format_help(ctx, formatter)


class _Command(_StyledHelp, TyperCommand):
    pass


class DeferredCommand(TyperCommand):
    """Metadata for listings. Typer builds the real command when it is selected."""

    def __init__(self, name, loader, *, help, settings, panel, source=None):
        super().__init__(
            name=name,
            help=help,
            short_help=settings.get("short_help"),
            hidden=settings.get("hidden", False),
            deprecated=settings.get("deprecated", False),
            rich_help_panel=panel,
        )
        self.loader = loader
        self.source = source
        if help is None and source is not None:
            # Typer assigned an instance attribute. Defer it until help or
            # completion actually asks for the description.
            del self.help

    @cached_property
    def help(self):
        from ._command_docs import command_description

        description = command_description(*self.source)
        if description is None:
            return self.command.help  # Decorated, re-exported or sourceless callable.
        return description

    @cached_property
    def command(self):
        return self.loader()


def load_command(data, module, markup):
    function = getattr(import_module(module), data["function_name"])
    app = typer.Typer(add_completion=False, rich_markup_mode=markup)
    settings = dict(data.get("kwargs", {}))
    settings["rich_help_panel"] = data.get("command_panel", "Functions")
    if settings.get("cls"):
        adjust_typer()  # An explicitly supplied command class owns its help renderer.
    else:
        settings["cls"] = _Command
    name = " | ".join(data["command_names"])
    app.command(name, **settings)(docstring_to_typer(function))
    return get_command(app)


def load_group(data, module, markup):
    settings = {"no_args_is_help": True, "invoke_without_command": True}
    settings.update(data.get("kwargs", {}))
    settings.update(
        name=" | ".join(data["group_names"]),
        help=data.get("group_help", ""),
        cls=AliasGroup,
        rich_markup_mode=markup,
    )
    app = typer.Typer(**settings)
    commands = data.get("sub_commands", [])
    if "commands_from" in data:
        commands = getattr(import_module(module), data["commands_from"])
    if "callback" in data:
        callback_module, name = data["callback"].split(":")
        app.callback()(getattr(import_module(callback_module), name))
    group = get_group(app)
    group.add_children(commands, data.get("sub_groups", []), module)
    return group


class AliasGroup(_StyledHelp, TyperGroup):
    _CMD_SPLIT_P = re.compile(r" ?[,|] ?")

    def add_children(self, commands, groups, parent_module=None):
        # Typer lists commands before groups, in registration order.
        for data in commands:
            settings = data.get("kwargs", {})
            module = data.get("function_module", parent_module)
            self.add_command(
                DeferredCommand(
                    " | ".join(data["command_names"]),
                    partial(load_command, data, module, self.rich_markup_mode),
                    help=settings.get("help"),
                    settings=settings,
                    panel=data.get("command_panel", "Functions"),
                    source=(module, data["function_name"]),
                )
            )
        for data in groups:
            settings = data.get("kwargs", {})
            module = data.get("group_module") or parent_module
            self.add_command(
                DeferredCommand(
                    " | ".join(data["group_names"]),
                    partial(load_group, data, module, self.rich_markup_mode),
                    help=data.get("group_help", ""),
                    settings=settings,
                    panel=settings.get("rich_help_panel"),
                )
            )

    def get_command(self, ctx, cmd_name):
        for name in self.commands:
            if cmd_name in self._CMD_SPLIT_P.split(name):
                cmd_name = name
                break
        return super().get_command(ctx, cmd_name)

    def resolve_command(self, ctx, args):
        name, command, rest = super().resolve_command(ctx, args)
        if isinstance(command, DeferredCommand):
            command = command.command
        return name, command, rest
