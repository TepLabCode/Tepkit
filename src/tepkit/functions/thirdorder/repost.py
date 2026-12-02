import os
import shutil
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from tepkit.cli import logger
from tepkit.config import CUSTOM_CONFIG_PATH, get_config


def prase_path(path_str: str) -> Path:
    if "%LocalAppData%" in path_str:
        path_str = path_str.replace("%LocalAppData%", os.getenv("LocalAppData") or "")
    return Path(path_str)


def _process_command_result(result, name):
    # Normal Output
    print(result.stdout)
    # Error Handling
    stderr = result.stderr
    if stderr:
        print(stderr)
        core_module = "Fourthorder_core" if name == "fourthorder" else "thirdorder_core"
        if ("ModuleNotFoundError" in stderr) and (core_module in stderr):
            raise ModuleNotFoundError(
                f"`{core_module}` is not properly installed.\n"
                f"You can retry after you have installed {core_module} properly."
            )
        elif ("ImportError" in stderr) and ("symspg" in stderr):
            raise ImportError(
                f"{name} can not find the `symspg.dll` or `libsymspg.so.2` file.\n"
                "You need to add the dir of the library file to your environment first."
            )
    #


def _get_nthorder_script(config: dict, name: str) -> Path:
    path = prase_path(config[name][f"{name}_vasp_path"])
    if name == "thirdorder":
        logger.warning(
            "With the release of thirdorder 2.0, Tepkit has deprecated its thirdorder "
            "vasp_sow and vasp_reap commands and will remove or rewrite them in a future release."
        )
        if not path.is_file():
            raise FileNotFoundError(
                f"Could not find thirdorder_vasp.py at `{path}`.\n"
                f"Edit `{CUSTOM_CONFIG_PATH}` and set thirdorder_vasp_path under [thirdorder] "
                "to the absolute path of thirdorder_vasp.py from a thirdorder release before 2.0.\n"
                "Alternatively, use the CLI included with thirdorder 2.0 or later."
            )
    elif not path.is_file():
        raise FileNotFoundError(
            f"Could not find Fourthorder_vasp.py at `{path}`.\n"
            f"Edit `{CUSTOM_CONFIG_PATH}` and set fourthorder_vasp_path under [fourthorder]."
        )
    return path


def _vasp_sow(args: tuple[int, int, int, str], name: str):
    config = get_config()
    thirdorder_vasp_path = _get_nthorder_script(config, name)
    python_command = Path(config["python"]["python_command"])
    if not Path("POSCAR").exists():
        raise FileNotFoundError("Can not found POSCAR in current directory.")
    command = f"{python_command} {thirdorder_vasp_path} sow {args[0]} {args[1]} {args[2]} {args[3]}"
    result = run(command, shell=True, text=True, capture_output=True)
    _process_command_result(result, name)


def vasp_sow_3rd(args: tuple[int, int, int, str]):
    """
    Run ``python thirdorder_vasp.py sow na nb nc cutoff`` command.

    Examples:
    >>> tepkit thirdorder vasp_sow -a 5 5 1 -2
    >>> tepkit thirdorder vasp_sow --args 4 4 4 6.3

    Required files:
    | POSCAR
    Output files:
    | 3RD.SPOSCAR
    | 3RD.POSCAR.*

    :typer args flag: -a, --args
    :typer args metavar: na nb nc cutoff
    """
    return _vasp_sow(args, "thirdorder")


def vasp_sow_4th(args: tuple[int, int, int, str]):
    """
    Run ``python Fourthorder_vasp.py sow na nb nc cutoff`` command.

    Examples:
    >>> tepkit fourthorder vasp_sow -a 5 5 1 -2
    >>> tepkit fourthorder vasp_sow --args 4 4 4 6.3

    Required files:
    | POSCAR
    Output files:
    | 4TH.SPOSCAR
    | 4TH.POSCAR.*

    :typer args flag: -a, --args
    :typer args metavar: na nb nc cutoff
    """
    return _vasp_sow(args, "fourthorder")


def _vasp_reap(args, work_dir, poscar, to, name):
    config = get_config()
    python_command = config["python"]["python_command"]
    nthorder_script = _get_nthorder_script(config, name).resolve()
    if not Path(poscar).is_file():
        raise FileNotFoundError(f"Could not find POSCAR at {poscar}.")

    output = "FORCE_CONSTANTS_4TH" if name == "fourthorder" else "FORCE_CONSTANTS_3RD"
    pattern = "job-*/vasprun.xml"
    files = sorted(Path(work_dir).glob(pattern))
    if not files:
        raise FileNotFoundError(f"No {pattern} files found in {work_dir}.")

    files_str = "".join(f"{file.resolve()}\n" for file in files)
    commands = [python_command, nthorder_script, "reap", *map(str, args)]
    with TemporaryDirectory(prefix="tepkit_vasp_reap_") as temp:
        temp_dir = Path(temp)
        shutil.copy(poscar, temp_dir / "POSCAR")
        result = run(
            commands,
            input=files_str,
            text=True,
            cwd=temp_dir,
            capture_output=True,
        )
        _process_command_result(result, name)
        result.check_returncode()
        if Path(to).exists():
            logger.warning(f"File {to} already exists, it will be overwritten.")
        shutil.copy(temp_dir / output, to)


def vasp_reap_3rd(
    args: tuple[int, int, int, str],
    work_dir: Path = "./",
    poscar: Path = "./POSCAR",
    to: Path = "./FORCE_CONSTANTS_3RD",
):
    """
    Run the thirdorder_vasp.py reap.

    :param args: The same na, nb, nc and cutoff used for sow.
    :param work_dir: The directory containing the numbered job-* folders from sow.
    :param poscar:  The path of POSCAR file.
    :param to: The path to save the FORCE_CONSTANTS_3RD file.
    :typer args metavar: na nb nc cutoff
    :typer args flag: -a, --args
    :typer work_dir flag: --from
    :typer poscar panel: Required Files
    :typer to     panel: Output Files
    """
    return _vasp_reap(args, work_dir, poscar, to, "thirdorder")


def vasp_reap_4th(
    args: tuple[int, int, int, str],
    work_dir: Path = "./",
    poscar: Path = "./POSCAR",
    to: Path = "./FORCE_CONSTANTS_4TH",
):
    """
    Run the Fourthorder_vasp.py reap.

    :param args: The same na, nb, nc and cutoff used for sow.
    :param work_dir: The directory containing the numbered job-* folders from sow.
    :param poscar: The original unit-cell POSCAR used for sow.
    :param to: The path to save the FORCE_CONSTANTS_4TH file.
    :typer args metavar: na nb nc cutoff
    :typer args flag: -a, --args
    :typer work_dir flag: --from
    :typer poscar panel: Required Files
    :typer to     panel: Output Files
    """
    return _vasp_reap(args, work_dir, poscar, to, "fourthorder")
