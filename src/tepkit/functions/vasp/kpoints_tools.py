from pathlib import Path
from typing import Literal

from tepkit.cli import logger
from tepkit.io.vasp import ExplicitKpoints, Kpoints, Poscar
from tepkit.utils.mpl_tools import Figure
from tepkit.utils.typing_tools import PathLike


def _plot_kpoints(
    kpoints: ExplicitKpoints,
    save_path: PathLike,
    axis: bool = True,
):
    """
    TODO：UnderTest
    """
    figure = Figure(
        height=1,
        # style="default",
        dpi=300,
    )
    figure.adjust_margin(
        left=170,
        right=40,
        bottom=120,
        top=40,
    )
    ax = figure.ax
    if axis:
        ax.axis("on")
        ax.tick_params(direction="out")
        ax.tick_params(top=False, right=False)
        # ax.set_xlabel("$k_x$")
        # ax.set_ylabel("$k_y$")
        figure.adjust_margin(
            left=170,
            right=40,
            bottom=100,
            top=40,
        )
    else:
        ax.axis("off")
        figure.adjust_margin(
            left=40,
            right=40,
            bottom=40,
            top=40,
        )
    kpoints.plot(ax=ax, save_path=save_path)
    logger.c.success(f"The visualization image has been saved to <cyan>{save_path}</>.")


def get_bz_kpoints(
    poscar: str = "./POSCAR",
    density: int = 10,
    edge_density: int = 15,
    save_path: str = "KPOINTS",
    preview: bool = False,
    mode: str = "half",
    unique: bool = False,
    grid: bool = False,
):
    """
    Generate the KPOINTS file covering the 2D Brillouin zone.

    :param poscar: Path to the POSCAR file used to obtain the reciprocal lattice.
    :param density: Interior sampling density. Use 0 to sample only Gamma in the interior.
    :param edge_density: Relative sampling density along Brillouin-zone boundary segments.
    :param save_path: Output path for the explicit KPOINTS file.
    :param preview: Save a plot of the k-points to <save_path>.png.
    :param mode: Sampling region ("full" or "half" Brillouin zone).
    :param unique: Remove duplicate k-points after merging interior and boundary points.
    :param grid: Request a regular grid of k-points.

    :typer poscar flag: --poscar, -p
    :typer density flag: --density, -d
    :typer edge_density flag: --edge-density, -e
    :typer save_path flag: --save-path, -s
    :typer preview flag: --preview, -v
    :typer mode flag: --mode, -m
    :typer unique flag: --unique, -u
    :typer grid flag: --grid, -g
    """
    poscar: Poscar = Poscar.from_file(poscar)
    kpoints = Kpoints.get_2d_bz_kpoints(
        b_lattice=poscar.get_reciprocal_lattice(with_2pi=False),
        density=density,
        edge_density=edge_density,
        mode=mode,
        unique=unique,
        grid=grid,
    )
    kpoints.to_file(save_path)
    logger.c.info(
        f"KPOINTS file with {kpoints.num_kpts} k-points has been saved to <cyan>{save_path}</>."
    )
    if preview:
        _plot_kpoints(kpoints, save_path=f"{save_path}.png")


def plot_ibzkpt(
    path: str = "Auto",
    poscar: Path = "./POSCAR",
    save_path: str = "Auto ({file_name}.png)",
    axis: bool = True,
):
    """
    Plot the visualization image of IBZKPT or Explicit-mode KPOINTS file.

    :param path: The path of IBZKPT or KPOINTS file.
    :param poscar: The path of POSCAR file.
    :param save_path: The path to save the image.

    :typer path argument:
    :typer poscar flag: --poscar
    :typer save_path flag: --to
    """
    if path == "Auto":
        if Path("IBZKPT").exists():
            path = Path("IBZKPT")
        elif Path("KPOINTS").exists():
            path = Path("KPOINTS")
        else:
            raise FileNotFoundError("No IBZKPT or KPOINTS file found.")
    else:
        path = Path(path)
    logger.c.step(f"Reading <i>k</>-points from <cyan>{path}</>.")
    kpoints = ExplicitKpoints.from_file(path)
    logger.c.step(f"Reading lattice from <cyan>{poscar}</>.")
    poscar = Poscar.from_file(poscar)
    kpoints.b_lattice = poscar.get_reciprocal_lattice(with_2pi=False)
    if save_path == "Auto ({file_name}.png)":
        save_path = Path(f"./{path.stem}.png")
    logger.c.step(f"Ploting...")
    _plot_kpoints(kpoints, save_path, axis=axis)


def generate_kpoints_in_vaspkit_style(
    poscar_path: str = "POSCAR",
    spacing: float = 0.02,
    dim: int = 3,
):
    from tepkit.io.vasp import RegularKpoints

    kpoints = RegularKpoints.from_vaspkit_style(
        poscar_path=poscar_path,
        spacing=spacing,
        dim=dim,
    )
    kpoints.to_file("KPOINTS")
