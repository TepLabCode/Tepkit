from tepkit.utils.colors import (
    tepkit_discrete_colormaps,
    tepkit_smooth_colormaps,
    tepkit_colors,
)
from matplotlib.colors import ListedColormap, LinearSegmentedColormap

Colormap = ListedColormap | LinearSegmentedColormap | str


def get_colormap(style: str) -> Colormap:
    """
    Return the colormap for a named Tepkit style, or pass through the name.

    [zh-CN]
    根据风格名称返回 Tepkit 色图；若名称未在 Tepkit 中定义，则原样返回。
    [/zh-CN]
    """
    if style in tepkit_discrete_colormaps.keys():
        return ListedColormap(tepkit_discrete_colormaps[style].values())
    elif style in tepkit_smooth_colormaps.keys():
        return LinearSegmentedColormap.from_list(style, tepkit_smooth_colormaps[style])
    else:
        return style


def get_colors(style: str = "tepkit_smart") -> list[str]:
    """
    Return the colors in the named discrete palette.

    [zh-CN]
    根据风格名称返回离散调色板中的颜色。
    [/zh-CN]
    """
    return tepkit_discrete_colormaps[style].values()


def get_color(name: str, style: str = "tepkit_smart") -> str:
    """
    Return the value of a named color in the selected palette.

    [zh-CN]
    根据颜色名称返回所选调色板中的对应颜色值。
    [/zh-CN]
    """
    return tepkit_discrete_colormaps[style][name]


if __name__ == "__main__":
    import matplotlib.pyplot as plt
    import numpy as np
    from tepkit import PACKAGE_ROOT

    plt.style.use(PACKAGE_ROOT / "utils/mpl_tools/styles" / "tepkit_basic.mplstyle")

    def test1():
        cmap = get_colormap("tepkit_safe")
        data = np.arange(100)[::-1].reshape(10, 10)
        plt.imshow(data, cmap=cmap, alpha=0.7)  # 绘制热图，使用 'viridis' 颜色映射
        plt.colorbar()  # 添加 colorbar
        plt.show()

    def test2():
        cmap = get_colormap("tepkit_rainbow")
        data = np.arange(21)[::-1].reshape(7, 3)
        plt.imshow(data, cmap=cmap)  # 绘制热图，使用 'viridis' 颜色映射
        plt.colorbar()  # 添加 colorbar
        plt.show()

    def test3():
        x = np.linspace(0, 1)
        y = np.sin(x * np.pi)

        for name, color in tepkit_colors["tepkit_smart"].items():
            plt.plot(x, y, c=color, label=name.capitalize(), lw=1.8, alpha=0.8)
            y = y * 0.9 - 0.1
        plt.legend(bbox_to_anchor=(1, 1))
        plt.tight_layout()
        plt.xlim(0, 1)
        plt.ylim(-1, 1.2)
        plt.show()

    def test4():
        cmap = get_colormap("tepkit_smart")
        N = 100
        x = np.random.rand(N)
        y = np.random.rand(N)
        colors = np.random.rand(N)
        area = np.pi * (10 * np.random.rand(N)) ** 2  # 0 to 15 point radii

        plt.scatter(x, y, s=area, c=colors, cmap=cmap, alpha=0.7)
        plt.show()

    def test5():
        plt.bar(
            range(10),
            np.random.rand(10),
            color=get_colors("tepkit_smart"),
            alpha=0.8,
        )
        categories = [x.capitalize() for x in tepkit_colors["tepkit_smart"].keys()]
        plt.xticks(range(len(categories)), categories, rotation=60, ha="right")
        plt.show()

    test1()
    test2()
    test3()
    test4()
    test5()
