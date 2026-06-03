# plot_config.py
# Matplotlib plotting defaults shared by analysis modules.
import matplotlib.pyplot as plt
from matplotlib import font_manager


def configure_korean_font():
    preferred_fonts = [
        "Malgun Gothic",
        "AppleGothic",
        "NanumGothic",
        "Noto Sans CJK KR",
        "Noto Sans KR",
        "Arial Unicode MS",
        "DejaVu Sans",
    ]
    installed_fonts = {font.name for font in font_manager.fontManager.ttflist}
    available_fonts = [font for font in preferred_fonts if font in installed_fonts]

    plt.rcParams["font.family"] = available_fonts or preferred_fonts
    plt.rcParams["axes.unicode_minus"] = False
