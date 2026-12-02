"""Link AutoAPI signatures to their definitions in a published Git revision."""

from functools import cache
import os
from pathlib import Path
import subprocess

from docutils import nodes
from sphinx import addnodes
from sphinx.pycode import ModuleAnalyzer


ROOT = Path(__file__).resolve().parents[2]
REPOSITORY = "https://github.com/TepLabCode/Tepkit"


def git(*args):
    try:
        result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True)
    except FileNotFoundError:
        return ""
    return result.stdout.decode("utf-8-sig") if result.returncode == 0 else ""


def published_revision():
    if sha := os.environ.get("GITHUB_SHA"):
        return sha
    # A local development branch may contain unpublished commits.
    for upstream in ("@{upstream}", "main@{upstream}"):
        if sha := git("merge-base", "HEAD", upstream).strip():
            return sha
    return git("rev-parse", "--verify", "HEAD").strip()


def definition(objects, name):
    obj = objects.get(name)
    if obj is None:
        return None
    if obj.type in {"module", "package"}:
        return Path(obj.obj["file_path"]).relative_to(ROOT).as_posix(), ""
    if original := obj.obj.get("original_path"):
        return definition(objects, original)
    # Members of a re-exported class inherit the class's original module.
    parent, _, member = name.rpartition(".")
    if location := definition(objects, parent):
        path, qualname = location
        return path, f"{qualname}.{member}" if qualname else member
    return None


@cache
def source_tags(revision, path):
    source = git("show", f"{revision}:{path}")
    return ModuleAnalyzer.for_string(source, path).find_tags() if source else {}


def add_source_links(app, doctree, docname):
    prefix = app.config.autoapi_root + "/"
    revision = app.config.github_source_revision
    if app.builder.format != "html" or not docname.startswith(prefix) or not revision:
        return

    owner = docname.removeprefix(prefix).replace("/", ".")
    objects = app.env.autoapi_all_objects
    for signature in doctree.findall(addnodes.desc_signature):
        if signature.parent.get("objtype") not in {"function", "method", "property", "class", "exception"}:
            continue
        name = signature["fullname"]
        if signature.get("module"):
            name = f"{signature['module']}.{name}"
        elif name not in objects:
            name = f"{owner}.{name}"
        location = definition(objects, name)
        if not location:
            continue
        path, qualname = location
        tag = source_tags(revision, path).get(qualname)
        if tag:
            _, start, end = tag
            url = f"{REPOSITORY}/blob/{revision}/{path}#L{start}-L{end}"
            label = nodes.inline("", "[Source]", classes=["viewcode-link"])
            signature += nodes.reference("", "", label, refuri=url)


def setup(app):
    app.add_config_value("github_source_revision", published_revision(), "html", types={str})
    app.connect("doctree-resolved", add_source_links)
    return {"version": "1", "parallel_read_safe": True, "parallel_write_safe": True}
