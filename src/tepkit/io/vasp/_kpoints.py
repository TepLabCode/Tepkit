from enum import StrEnum
from typing import Literal

import numpy as np

from tepkit.cli import logger
from tepkit.core.structure import abc_to_xyz
from tepkit.io import StructuredTextFile, array_to_string
from tepkit.utils.typing_tools import NumpyArray, NumpyArrayNx3, Self
from tepkit.types import number


class Kpoints(StructuredTextFile):
    """
    Base class for VASP KPOINTS-like structured files.

    Ref:

    - https://www.vasp.at/wiki/index.php/KPOINTS
    """

    default_file_name = "KPOINTS"

    class Mode(StrEnum):
        """Supported KPOINTS coordinate/generation modes."""

        # Automatic / 自动生成 k 点
        Automatic = "Automatic"  # Deprecated
        Gamma = "Gamma"
        Monkhorst = "Monkhorst"
        # Explicit / 手动指定 k 点
        Cartesian = "Cartesian"  # xyz
        Fractional = "Fractional"  # abc
        # Line Mode
        Line = "Line"

        @classmethod
        def from_string(cls, string: str) -> Self:
            """
            Parse mode text into a `Kpoints.Mode`.

            - VASP's ``Reciprocal`` is normalized to ``Fractional``.
            - Matching is case-insensitive.
            """
            string = string.strip().capitalize()
            if string == "Reciprocal":
                return cls.Fractional
            return cls(string)

        def to_pymatgen(self):
            """
            Convert this mode to pymatgen's `KpointsSupportedModes` enum value.
            """
            from pymatgen.io.vasp.inputs import KpointsSupportedModes

            replace_dict = {
                "Fractional": "Reciprocal",
                "Line": "Line_mode",
            }
            return KpointsSupportedModes[replace_dict.get(self.name, self.name)]

    def __init__(self):
        """Initialize with default comment line."""
        super().__init__()

        self.comment: str = "KPOINTS"
        """Comment on the first line of the KPOINTS file."""

    @staticmethod
    def get_2d_bz_kpoints(
        b_lattice,
        density: int = 10,
        edge_density: int = 15,
        scale: float = 1.0 + 1e-5,
        mode: Literal["full", "half"] = "half",
        unique: bool = False,
        grid: bool = False,
    ):
        """
        Generate explicit 2D Brillouin-zone k-points.

        The output combines:

        1) Interior fill points (weight=1), and
        2) Boundary/path points (weight=0).

        Args:
            b_lattice: Reciprocal lattice basis vectors.
            density: Interior sampling density; `0` means Gamma-only.
            edge_density: Relative sampling density along BZ boundary segments.
            scale: Slight shrink/expand factor for robust point-in-polygon checks.
            mode: Sampling region style (`full` or `half`).
            unique: If True, remove duplicated k-points after merge.
            grid: Force the kpoints to be a grid.

        Returns:
            ExplicitKpoints: Combined fill + edge explicit k-points in fractional mode.
        """
        from matplotlib.patches import Polygon
        from tepkit.core.high_symmetry_points import HighSymmetryPoints2D
        from tepkit.core.structure import xyz_to_abc

        hsps = HighSymmetryPoints2D(b_lattice=b_lattice)
        df = hsps.get_boundary_df()
        bz = Polygon(
            df[["k_a", "k_b"]].values, edgecolor="black", facecolor="none"
        ).get_path()

        abc = []
        match density:
            case 0:
                # Gamma-only point.
                abc.append((0.0, 0.0, 0.0))
            case n if isinstance(n, int) and n > 0:
                n = 2 * density + 1
                match mode:
                    case "full":
                        a_s = b_s = np.linspace(start=-1, stop=1, num=2 * n - 1)
                    case "half":
                        a_s = np.linspace(start=-1, stop=1, num=2 * n - 1)
                        b_s = np.linspace(start=0, stop=1, num=n)
                    case "quarter":
                        # TODO
                        raise NotImplementedError(
                            "The quarter style is not supported yet."
                        )
                    case _:
                        raise ValueError(f"Unknown style: {mode}.")
                # Keep points that fall inside the BZ polygon.
                for a in a_s:
                    for b in b_s:
                        if bz.contains_point((a / scale, b / scale)):
                            abc.append((a, b, 0.0))
            case _:
                raise Exception(
                    f"density can only be non-negative integer but not {density}."
                )
        abc = np.array(abc)
        if grid:
            # Force the kpoints to be a grid.
            a_s = np.linspace(start=min(abc[0]), stop=max(abc[0]), num=2 * n - 1)
            b_s = np.linspace(start=min(abc[1]), stop=max(abc[1]), num=n)
            pass

        kpoints_fill = ExplicitKpoints(
            comment=f"Fill(density={density})",
            mode=Kpoints.Mode.Fractional,
            kpts=abc,
            kpts_weights=[1] * len(abc),
        )

        # Path (boundary polyline sampling)
        # Get ordered boundary high-symmetry points for the requested BZ mode.
        df = hsps.get_boundary_df(mode=mode)
        # Collect sampled Cartesian points along each boundary segment.
        xyz = []
        # Use the first boundary-point norm as a reference length to scale per-segment sampling count.
        distance1 = np.linalg.norm(df.iloc[0]["k_xyz"])
        for i in range(1, len(df)):
            # Consecutive boundary endpoints in Cartesian reciprocal space.
            xyz1 = df.iloc[i - 1]["k_xyz"]
            xyz2 = df.iloc[i]["k_xyz"]
            # Segment length determines how many interpolation points to allocate.
            distance = np.linalg.norm(xyz2 - xyz1)
            num = int(distance / distance1 * edge_density) + 1
            # Sample segment points; exclude endpoint to avoid duplicates between adjacent segments.
            xyz.append(np.linspace(start=xyz1, stop=xyz2, num=num, endpoint=False))
        # Flatten all sampled segments into a single (N, 3) array.
        xyz = np.concatenate(xyz)
        # Append the final boundary endpoint to close the full boundary path.
        xyz = np.append(xyz, [df.iloc[-1]["k_xyz"]], axis=0)
        abc = xyz_to_abc(xyz, b_lattice)
        # Build edge-only k-points with zero weights.
        kpoints_edge = ExplicitKpoints(
            comment=f"Edge(density={edge_density})",
            mode=Kpoints.Mode.Fractional,
            kpts=abc,
            kpts_weights=[0] * len(abc),
        )

        # Result
        kpoints = kpoints_fill + kpoints_edge
        if unique:
            kpoints = kpoints.unique()
        kpoints.b_lattice = b_lattice

        return kpoints


class ExplicitKpoints(Kpoints):
    """
    Explicitly listed VASP KPOINTS.

    Ref:

    - https://www.vasp.at/wiki/index.php/KPOINTS
    """

    def __init__(
        self,
        mode: str | Kpoints.Mode,
        kpts: NumpyArrayNx3[float] | list[list[float]],
        kpts_weights: Literal[0] | NumpyArray[float] | list[float],
        comment: str = "KPOINTS",
    ):
        """
        Args:
            mode: Coordinate mode (`Cartesian` or `Fractional`/`Reciprocal`).
            kpts: Nx3 k-point coordinates.
            kpts_weights: Length-N weights, or integer `0` to broadcast all zeros.
            comment: Header line for serialized file.
        """
        super().__init__()
        self.comment = comment
        self.coordinates_mode: Kpoints.Mode = Kpoints.Mode.from_string(mode)
        """The coordinate mode. Cartesian or Reciprocal."""
        self.kpts: NumpyArrayNx3[float] = np.array(kpts)
        # Check and convert kpts_weights
        match kpts_weights:
            case n if isinstance(n, int) and n == 0:
                kpts_weights = [0] * len(kpts)
            case n if isinstance(n, int):
                raise ValueError(
                    "The value of kpts_weights can only be 0 or a integer list."
                )
            case n if len(n) != len(kpts):
                raise ValueError(
                    "The length of kpts_weights should be the same as kpts."
                )
            case _:
                pass
        self.kpts_weights: NumpyArray[float] = np.array(kpts_weights)
        self.b_lattice = None

    @property
    def num_kpts(self) -> int:
        """Number of explicit k-points."""
        return len(self.kpts)

    @property
    def df(self):
        """
        Return k-points as a DataFrame in Cartesian xyz with weight column.

        Requires `self.b_lattice` when current coordinate mode is fractional.
        """
        import pandas as pd

        if self.coordinates_mode == self.Mode.Cartesian:
            xyz = self.kpts
        elif self.coordinates_mode == self.Mode.Fractional:
            if self.b_lattice is None:
                raise ValueError(
                    "Please set the ExplicitKpoints.b_lattice to use this property."
                )
            xyz = abc_to_xyz(self.kpts, self.b_lattice)
        else:
            raise ValueError(
                "The coordinates mode should be either 'Cartesian' or 'Reciprocal'."
            )

        df = pd.DataFrame(
            {
                "k_x": xyz[:, 0],
                "k_y": xyz[:, 1],
                "k_z": xyz[:, 2],
                "k_weight": self.kpts_weights,
            }
        )
        return df

    @classmethod
    def from_string(cls, string: str) -> Self:
        """
        Parse explicit KPOINTS text into an `ExplicitKpoints` object.
        """
        lines = [line.strip() for line in string.splitlines()]
        comment = lines[0]
        num_kpts = int(lines[1])
        match num_kpts:
            case n if n < 0:
                # Invalid format.
                raise ValueError("The number of kpoints should be non-negative.")
            case 0:
                # Automatic generation kpoints.
                raise NotImplementedError(
                    "The automatic generation kpoints is not supported yet."
                )
            case n if n > 0:
                # Right result, continue.
                pass
            case _:
                # Should never reach here.
                raise Exception
        match lines[2].lower()[0]:
            case "l":
                # mode = cls.Mode.Line
                raise NotImplementedError("The line mode is not supported yet.")
            case "c" | "k":
                mode = cls.Mode.Cartesian
            case "f" | "r":
                mode = cls.Mode.Fractional
            case _:
                logger.warning(
                    f"Unknown coordinates mode: {lines[2]}, fallback to Reciprocal (Fractional) mode."
                )
                mode = cls.Mode.Fractional
        kpts = []
        kpts_weights = []
        for i in range(3, 3 + num_kpts):
            kpt_line = lines[i].split()
            kpt = [float(x) for x in kpt_line[:3]]
            kpt_weight = float(kpt_line[3])
            kpts.append(kpt)
            kpts_weights.append(kpt_weight)
        next_i = 3 + num_kpts
        if len(lines) > next_i:
            line = lines[next_i].strip()
            if line:
                if line[0].lower() == "t":
                    raise NotImplementedError(
                        "The tetrahedron method is not supported yet."
                    )
                else:
                    logger.warning(
                        f"Unknown content after all kpoints: {line}, ignored."
                    )
        return cls(
            mode=mode,
            kpts=kpts,
            kpts_weights=kpts_weights,
            comment=comment,
        )

    def to_string(self):
        """
        Serialize to VASP explicit KPOINTS text format.
        """
        kpts_lines = []
        for i, kpt in enumerate(self.kpts):
            weight = self.kpts_weights[i]
            weight_str = str(int(weight)) if weight.is_integer() else str(weight)
            kpts_line = (
                array_to_string(kpt, fmt="% 20.14f", delimiter="")
                + " " * 13
                + weight_str
            )
            kpts_lines.append(kpts_line)
        blocks = [
            self.comment,
            str(self.num_kpts),
            self.coordinates_mode,
            "\n".join(kpts_lines),
        ]
        return "\n".join(blocks)

    def get_pymatgen_kpoints(self):
        """
        Convert to pymatgen `Kpoints` object.
        """
        from pymatgen.io.vasp import Kpoints as PymatgenKpoints
        from pymatgen.io.vasp.inputs import KpointsSupportedModes

        match self.coordinates_mode:
            case "Cartesian":
                mode = KpointsSupportedModes.Cartesian
            case "Reciprocal":
                mode = KpointsSupportedModes.Reciprocal
            case _:
                raise ValueError(
                    "The coordinates mode should be either 'Cartesian' or 'Reciprocal'."
                )

        return PymatgenKpoints(
            comment=self.comment,
            style=mode,
            num_kpts=self.num_kpts,
            kpts=self.kpts,
            kpts_weights=self.kpts_weights.tolist(),
        )

    def __add__(self, other):
        """
        Concatenate two explicit k-point sets with the same coordinate mode.
        """
        if self.coordinates_mode != other.coordinates_mode:
            raise ValueError(
                "The coordinates mode of the two kpoints should be the same."
            )
        result = ExplicitKpoints(
            mode=self.coordinates_mode,
            kpts=np.concatenate((self.kpts, other.kpts)),
            kpts_weights=np.concatenate((self.kpts_weights, other.kpts_weights)),
        )
        result.comment = self.comment + " + " + other.comment
        return result

    def plot(self, ax=None, show=False, save_path=None):
        """
        Plot 2D Brillouin zone and explicit k-points.

        Requires:
            `self.b_lattice` to be set.
        """
        from matplotlib import pyplot as plt
        from tepkit.utils.mpl_tools.plotters import (
            BrillouinZone2DPlotter,
            ExplicitKpoints2DPlotter,
        )

        if self.b_lattice is None:
            raise ValueError(
                "Please set the ExplicitKpoints.b_lattice to use this method."
            )
        pltr = BrillouinZone2DPlotter(b_lattice=self.b_lattice)
        pltr.base_vectors_length = 0.7
        if ax is None:
            fig, ax = plt.subplots()
        pltr.plot(ax)
        ExplicitKpoints2DPlotter(kpoints=self).plot(ax)
        ax.axis("equal")
        if show:
            plt.show()
        if save_path is not None:
            plt.savefig(save_path, dpi=300)
        return ax

    def show(self):
        """Convenience wrapper to show the k-point plot immediately."""
        self.plot(show=True)

    def unique(self):
        """
        Remove duplicated k-points while preserving first occurrence order.
        """
        _, idx = np.unique(self.kpts, axis=0, return_index=True)
        idx = np.sort(idx)
        self.kpts = self.kpts[idx]
        self.kpts_weights = self.kpts_weights[idx]
        return self


class LinemodeKpoints(Kpoints):
    """Line-mode KPOINTS representation for band-structure style paths."""

    def __init__(
        self,
        kpts_per_segment: int,
        mode: str | Kpoints.Mode,
        kpts: NumpyArrayNx3[float] | list[list[float]],
        kpts_comments: list[str] | None = None,
        comment: str = "KPOINTS",
    ):
        """
        Args:
            kpts_per_segment: Number of interpolated points per path segment.
            mode: Coordinate mode (currently only fractional parsing supported).
            kpts: Path endpoint coordinates.
            kpts_comments: Optional labels/comments per path point.
            comment: Header line for serialized file.
        """
        super().__init__()
        self.kpts_per_segment = kpts_per_segment
        self.comment = comment
        self.coordinates_mode: Kpoints.Mode = Kpoints.Mode.from_string(mode)
        """The coordinate mode. Cartesian or Reciprocal."""
        self.kpts: NumpyArrayNx3[float] = np.array(kpts)
        if kpts_comments is not None and len(kpts_comments) != len(kpts):
            raise ValueError("The length of kpts_comments should be the same as kpts.")
        self.kpts_comments: list[str] | None = kpts_comments

    @classmethod
    def from_string(cls, string: str) -> Self:
        """
        Parse line-mode KPOINTS text into a `LinemodeKpoints` object.
        """
        lines = [line.strip() for line in string.splitlines()]
        comment = lines[0]
        kpts_per_segment = int(lines[1])
        if kpts_per_segment <= 0:
            raise ValueError("The number of kpoints per segment should be positive.")
        if lines[2].lower()[0] != "l":
            raise ValueError(f"This file is not in line mode: {lines[2]}")
        match lines[3].lower()[0]:
            case "c" | "k":
                mode = cls.Mode.Cartesian
                raise NotImplementedError("The Cartesian mode is not supported yet.")
            case "f" | "r":
                mode = cls.Mode.Fractional
            case _:
                logger.warning(
                    f"Unknown coordinates mode: {lines[2]}, fallback to Reciprocal (Fractional) mode."
                )
                mode = cls.Mode.Fractional

        kpts = []
        kpts_comments = []
        for line in lines[4:]:
            data = line.split()
            match len(data):
                case 4:
                    k_a, k_b, k_c = map(float, data[:3])
                    k_comment = data[3]
                case 3:
                    k_a, k_b, k_c = map(float, data[:3])
                    k_comment = ""
                case 0:
                    continue
                case _:
                    raise ValueError(f"Invalid line: {line}")
            kpts.append((k_a, k_b, k_c))
            kpts_comments.append(k_comment)
        return cls(
            kpts_per_segment=kpts_per_segment,
            mode=mode,
            kpts=kpts,
            kpts_comments=kpts_comments,
            comment=comment,
        )


class RegularKpoints(Kpoints):
    """Regular (Gamma/Monkhorst) mesh KPOINTS representation."""

    def __init__(
        self,
        n_abc: tuple[int, int, int] = (1, 1, 1),
        *,
        comment: str = "KPOINTS",
        mode: str | Kpoints.Mode = Kpoints.Mode.Gamma,
        shift_abc: tuple[number, number, number] = (0, 0, 0),
    ):
        """
        Args:
            n_abc: Mesh subdivisions along reciprocal a/b/c.
            comment: Header line for file.
            mode: Mesh mode (`Gamma` or `Monkhorst`).
            shift_abc: Mesh shifts along reciprocal a/b/c.
        """
        super().__init__()
        self.comment: str = comment
        self.mode: Kpoints.Mode = Kpoints.Mode(mode)
        self.n_abc: tuple[int, int, int] = n_abc
        self.shift_abc: tuple[number, number, number] = shift_abc

    def to_string(self):
        """Serialize regular-mesh KPOINTS to VASP text format."""
        lines = [
            self.comment,
            "0",
            str(self.mode),
            " ".join(map(str, self.n_abc)),
            " ".join(map(str, self.shift_abc)),
        ]
        return "\n".join(lines)

    @classmethod
    def from_vaspkit_style(cls, poscar, spacing=0.02, dim: int = 3):
        """
        Create a Gamma-centered regular mesh using a VASPKIT-like spacing rule.

        Args:
            poscar: POSCAR path/object accepted by `Poscar.from_auto`.
            spacing: Target reciprocal spacing magnitude.
            dim: Dimensionality to mesh (1, 2, or 3).

        Returns:
            RegularKpoints: Mesh with `n_abc` inferred from reciprocal lengths.
        """
        if dim not in [1, 2, 3]:
            raise ValueError("dim must be 1, 2, or 3.")

        from tepkit.io.vasp import Poscar

        # Read poscar
        poscar = Poscar.from_auto(poscar)
        b_lattice = poscar.reciprocal_lattice

        # Initialize k-mesh
        n_abc: list[int] = [1, 1, 1]

        # calculate k-mesh
        for i in range(dim):
            b_i = b_lattice[i]
            b_i_length = float(np.linalg.norm(b_i))
            n_abc[i] = max(1, round(b_i_length / (2 * np.pi * spacing)))  # n >= 1

        # Return
        return cls(
            n_abc=(n_abc[0], n_abc[1], n_abc[2]),
            mode=Kpoints.Mode.Gamma,
            comment=f"K-Spacing Value to Generate {dim}D K-Mesh: {spacing}",
        )


class Ibzkpt(ExplicitKpoints):
    """
    IBZKPT representation (inherits explicit k-point behavior).

    Ref:

    - https://www.vasp.at/wiki/index.php/KPOINTS
    - https://www.vasp.at/wiki/index.php/IBZKPT
    """

    default_file_name = "IBZKPT"
