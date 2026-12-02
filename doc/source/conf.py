# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

from pathlib import Path
import re
import sys
from textwrap import indent
import tomllib

from docutils import nodes
from docutils.utils.math.latex2mathml import tex2mathml
from sphinx.locale import _
from sphinx.util.math import get_node_equation_number

project = "Tepkit"
copyright = "2024–2025, TepLab"
author = "TepLab"
with (Path(__file__).resolve().parents[2] / "pyproject.toml").open("rb") as metadata:
    release = tomllib.load(metadata)["project"]["version"]

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "extensions"))
extensions = [
    "github_source",
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    # "sphinx.ext.doctest",
    # "sphinx.ext.intersphinx",
    # "sphinx.ext.todo",
    # "sphinx.ext.coverage",
    # "sphinx.ext.ifconfig",
    # "sphinx.ext.viewcode",
    "sphinx.ext.githubpages",
    "sphinx.ext.napoleon",
    "sphinxcontrib.mermaid",
]

templates_path = ["_templates"]
exclude_patterns = []

locale_dirs = ["locale/"]  # path is example but recommended.
gettext_compact = False  # optional.

suppress_warnings = ["toc.duplicated"]


# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

# html_theme = "alabaster"
html_static_path = ["_static"]
html_css_files = [
    "css/custom.css",
]
html_js_files = [("js/chinese-notes.js", {"defer": "defer"})]

# Custom
html_title = "Tepkit Documentation"
html_math_renderer = "mathml"
add_module_names = False

autodoc_member_order = "bysource"
autodoc_default_options = {
    "undoc-members": False,
    "autoclass_content": "both",
    "toc_object_entries_show_parents": "hide",
}

# Theme
html_theme = "sphinx_book_theme"
html_theme_options = {
    "article_header_end": ["article-header-buttons.html", "chinese-notes-toggle.html"],
}

# AutoAPI
extensions.append("autoapi.extension")
autoapi_dirs = ["../../src/tepkit"]
autoapi_template_dir = "../templates/autoapi"
autoapi_options = [
    "members",
    # "inherited-members",
    "undoc-members",
    # "private-members",  # Display private objects (eg. _foo in Python)
    "show-inheritance",
    # "show-inheritance-diagram",
    "show-module-summary",
    "special-members",
    "imported-members",
]
autoapi_add_toctree_entry = False
autoapi_python_class_content = "both"
autoapi_own_page_level = "class"
autoapi_keep_files = True
suppress_warnings += ["autoapi.python_import_resolution"]
exclude_patterns += [
    "autoapi/tepkit/index.rst",
    "autoapi/tepkit/__main__/*",
    "autoapi/tepkit/cli/*",
    "autoapi/tepkit/config/*",
]
# autoapi_member_order = "groupwise"


def autoapi_prepare_jinja_env(jinja_env):
    def replace_typehint(value):
        value = value.replace("tepkit.utils.typing_tools.", "")
        return value

    jinja_env.filters["replace_typehint"] = replace_typehint


def skip_util_classes(app, what, name, obj, skip, options):
    if "logger" in name:
        skip = True
    if what == "package" and "functions" in name:
        skip = True
    if "autoapi_skip" in name:
        skip = True
    return skip


def render_mathml(translator, node):
    # Emit native MathML so equations work when reading local HTML offline.
    block = isinstance(node, nodes.math_block)
    tag = "div" if block else "span"
    translator.body.append(translator.starttag(node, tag, "", CLASS="math notranslate"))
    if block and node.get("number"):
        number = get_node_equation_number(translator, node)
        translator.body.append(f'<span class="eqno">({number})')
        translator.add_permalink_ref(node, _("Link to this equation"))
        translator.body.append("</span>")
    translator.body.append(tex2mathml(node.astext(), as_block=block))
    translator.body.append(f"</{tag}>")
    raise nodes.SkipNode


def format_chinese_notes(app, what, name, obj, options, lines):
    if "[zh-CN]" not in lines:
        return

    def container(match):
        body = indent(match.group(1), "   ")
        return f"\n.. container:: zh-cn-note language-zh-CN\n\n{body}\n"

    text = re.sub(r"^\[zh-CN\]\n(.*?)\n\[/zh-CN\]$", container,
                  "\n".join(lines), flags=re.MULTILINE | re.DOTALL)
    lines[:] = text.split("\n")


def setup(sphinx):
    sphinx.connect("autoapi-skip-member", skip_util_classes)
    sphinx.connect("autodoc-process-docstring", format_chinese_notes)
    sphinx.add_html_math_renderer("mathml", (render_mathml, None), (render_mathml, None))


# Markdown
extensions.append("myst_parser")
