# Placeholder
"""
Project BEACON
Theme Engine

Defines the visual design language used by every renderer.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Colors:
    """Official BEACON color palette."""

    avc_blue: str = "#174A7E"
    beacon_maroon: str = "#8B0029"

    white: str = "#FFFFFF"
    black: str = "#000000"

    border: str = "#CFD8E3"

    panel_background: str = "#EEF4FB"
    page_background: str = "#FFFFFF"

    text_primary: str = "#202124"
    text_secondary: str = "#5F6368"


@dataclass(frozen=True)
class Fonts:
    """Font sizes (points)."""

    title: int = 22
    subtitle: int = 11

    heading: int = 12
    body: int = 10
    caption: int = 8


@dataclass(frozen=True)
class Spacing:
    """Spacing scale."""

    xs: int = 4
    sm: int = 8
    md: int = 16
    lg: int = 24
    xl: int = 32


@dataclass(frozen=True)
class Borders:
    """Border sizes."""

    thin: float = 0.5
    normal: float = 1.0
    thick: float = 2.0


@dataclass(frozen=True)
class Page:
    """Standard page configuration."""

    top_margin: float = 0.5
    bottom_margin: float = 0.5

    left_margin: float = 0.5
    right_margin: float = 0.5


@dataclass(frozen=True)
class Theme:
    """Master theme."""

    colors: Colors = Colors()
    fonts: Fonts = Fonts()
    spacing: Spacing = Spacing()
    borders: Borders = Borders()
    page: Page = Page()