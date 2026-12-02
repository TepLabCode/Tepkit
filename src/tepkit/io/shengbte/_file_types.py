from pathlib import Path
from pandas import DataFrame
from tepkit.io import File, TableTextFile
from tepkit.utils.typing_tools import PathLike, Self

__all__ = [
    "SubdirFile",
    "OmegaShapedFile",
    "OmegaLengthFile",
    "OmegaParalleledFile",
    "NticksLengthFile",
    "TemperatureLengthFile",
]


class SubdirFile(File):
    """
    Base class for files in ShengBTE's temperature-specific subdirectories.

    [zh-CN]
    ShengBTE 各温度子目录下文件的基类。
    [/zh-CN]
    """

    t: int = None
    """ The temperature (K) of the subdir. """

    @classmethod
    def from_dir(
        cls,
        path: PathLike = None,
        file_name: str = None,
        t: int = None,  # @override: New Argument
    ) -> Self:
        """
        Read a file from the directory for temperature ``t`` (e.g. ``T300K``).
        """
        if t is not None:
            path = Path(path) / f"T{t}K"
        obj = super().from_dir(path, file_name)
        obj.t = t
        return obj


class OmegaShapedFile(TableTextFile):
    """
    Data file with the same shape as ``BTE.omega``.

    [zh-CN]
    与 ``BTE.omega`` 的数据形状相同的数据文件。
    [/zh-CN]

    Shape: ``(n_qpoints, n_modes)``

    Supported Files:

    - ``BTE.gruneisen``
    - ``BTE.omega``
    - ``BTE.P3*``
    - ``BTE.P4*``
    """

    def __init__(self, omega=None):
        super().__init__()
        self.omega = omega

    def set_mode_names(self, names=None):
        df = self.df
        df.columns = df.columns.map(str)
        if names is None:
            df.columns.values[0:3] = ["ZA", "TA", "LA"]
            df.columns.values[3:] = [
                f"Optical-{i}" for i in range(1, len(df.columns.values[3:]) + 1)
            ]
        elif len(names) != len(self.df.columns.values):
            raise ValueError(
                "Length of names should be equal to the number of columns."
            )
        else:
            df.columns.values = names
        self.df = df

    def plot(self, ax, x_unit="rad/ps", colors=None, group="111n"):
        if self.omega is None:
            raise ValueError("omega is not set")
        y_table = self.df.values
        self.omega.plot_with(ax, y_table, x_unit=x_unit, colors=colors, group=group)


class OmegaLengthFile(TableTextFile):
    """
    Data file with one row per phonon frequency.

    [zh-CN]
    每个声子频率对应一行的数据文件。
    [/zh-CN]

    Shape: ``(n_qpoints * n_modes, [Any])``

    Supported Files:

    - ``BTE.v*``
    """

    column_indices = {
        "quantity": ["Angular Frequency"],
        "unit": ["rad/ps"],
    }
    column_indices_autofill = {"prefix": "Column-", "start": 0}


class OmegaParalleledFile(TableTextFile):
    """
    Two-column data file containing a phonon frequency and its associated value.

    [zh-CN]
    由声子频率及其对应数值两列组成的数据文件。
    [/zh-CN]

    Shape: ``(n_qpoints * n_modes, 2)``

    Supported Files:

    - ``BTE.w*``
    - ``T*K/BTE.WP3*``
    - ``T*K/BTE.WP4*``
    - ``T*K/BTE.w*``
    """

    column_indices = {
        "quantity": ["Angular Frequency"] + ["Value"],
        "unit": ["rad/ps"] + ["-"],
    }

    def reshape_to(self, shape):
        y = self.df.iloc[:, 1]
        return DataFrame(y.values.reshape(shape, order="F"))


class NticksLengthFile(TableTextFile):
    """
    Data file whose row count is determined by ``nticks`` (default 100).

    [zh-CN]
    数据文件的行数由参数 ``nticks`` 决定，默认值为 100。
    [/zh-CN]

    Shape: ``(n_qpoints * n_modes, [Any])``

    Supported Files:

    - ``BTE.dos``
    - ``BTE.pdos``
    - ``T*K/BTE.cumulative_kappa*``
    """

    pass


class TemperatureLengthFile(TableTextFile):
    """
    Data file with one row per temperature and the temperature in the first column.

    [zh-CN]
    每个温度对应一行，且第一列为温度的数据文件。
    [/zh-CN]

    Shape: ``(Ts, T + [Any])``

    Supported Files:

    - ``BTE.*VsT*``
    """

    default_from_file_config = {
        "sep": r"\s+",
        "header": None,
        "skiprows": 0,
    }
    column_indices = {
        "quantity": ["Temperature"],
        "unit": ["K"],
    }
    column_indices_autofill = {"prefix": "Column-", "start": 0}

    def __init__(self):
        super().__init__()
