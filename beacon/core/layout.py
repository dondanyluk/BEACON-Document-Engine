"""Grid and page-layout primitives for Project BEACON.

The layout engine is renderer-independent. It describes page regions, rows,
columns, spacing, and placement decisions without importing Word, PDF, or HTML
libraries.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Iterable

GRID_COLUMNS = 12


class PageRegion(StrEnum):
    """Logical areas of a BEACON document page."""

    HEADER = "header"
    TITLE = "title"
    METADATA = "metadata"
    INFORMATION = "information"
    CONTENT = "content"
    APPROVAL = "approval"
    FOOTER = "footer"


class HorizontalAlignment(StrEnum):
    LEFT = "left"
    CENTER = "center"
    RIGHT = "right"
    JUSTIFY = "justify"


class VerticalAlignment(StrEnum):
    TOP = "top"
    CENTER = "center"
    BOTTOM = "bottom"


@dataclass(frozen=True, slots=True)
class Insets:
    """Padding or margin values measured in points."""

    top: float = 0.0
    right: float = 0.0
    bottom: float = 0.0
    left: float = 0.0

    def __post_init__(self) -> None:
        for name, value in (
            ("top", self.top),
            ("right", self.right),
            ("bottom", self.bottom),
            ("left", self.left),
        ):
            if value < 0:
                raise ValueError(f"Inset {name} cannot be negative")


@dataclass(frozen=True, slots=True)
class GridItem:
    """One object positioned within a 12-column grid row."""

    key: str
    span: int = GRID_COLUMNS
    start: int | None = None
    min_height: float = 0.0
    padding: Insets = field(default_factory=Insets)
    horizontal_alignment: HorizontalAlignment = HorizontalAlignment.LEFT
    vertical_alignment: VerticalAlignment = VerticalAlignment.TOP

    def __post_init__(self) -> None:
        if not self.key.strip():
            raise ValueError("GridItem key cannot be blank")
        if not 1 <= self.span <= GRID_COLUMNS:
            raise ValueError(f"GridItem span must be between 1 and {GRID_COLUMNS}")
        if self.start is not None:
            if not 1 <= self.start <= GRID_COLUMNS:
                raise ValueError(f"GridItem start must be between 1 and {GRID_COLUMNS}")
            if self.start + self.span - 1 > GRID_COLUMNS:
                raise ValueError("GridItem exceeds the 12-column grid")
        if self.min_height < 0:
            raise ValueError("GridItem min_height cannot be negative")


@dataclass(frozen=True, slots=True)
class GridPlacement:
    """Resolved placement of a grid item."""

    item: GridItem
    row_index: int
    start_column: int
    end_column: int

    def __post_init__(self) -> None:
        if self.row_index < 1:
            raise ValueError("row_index must be at least 1")
        if not 1 <= self.start_column <= GRID_COLUMNS:
            raise ValueError("start_column is outside the grid")
        if not 1 <= self.end_column <= GRID_COLUMNS:
            raise ValueError("end_column is outside the grid")
        if self.end_column < self.start_column:
            raise ValueError("end_column cannot precede start_column")


@dataclass(frozen=True, slots=True)
class GridRow:
    """A row containing one or more grid items."""

    items: tuple[GridItem, ...]
    gap: float = 8.0
    min_height: float = 0.0

    def __post_init__(self) -> None:
        if not self.items:
            raise ValueError("GridRow requires at least one item")
        if self.gap < 0:
            raise ValueError("GridRow gap cannot be negative")
        if self.min_height < 0:
            raise ValueError("GridRow min_height cannot be negative")

        occupied: set[int] = set()
        for item in (item for item in self.items if item.start is not None):
            assert item.start is not None
            columns = set(range(item.start, item.start + item.span))
            if occupied.intersection(columns):
                raise ValueError("Explicit GridItem placements overlap")
            occupied.update(columns)

    @classmethod
    def from_items(
        cls,
        items: Iterable[GridItem],
        *,
        gap: float = 8.0,
        min_height: float = 0.0,
    ) -> "GridRow":
        return cls(items=tuple(items), gap=gap, min_height=min_height)

    def resolve(self, row_index: int = 1) -> tuple[GridPlacement, ...]:
        """Resolve each item to a concrete column range."""

        if row_index < 1:
            raise ValueError("row_index must be at least 1")

        occupied = [False] * GRID_COLUMNS
        placements: list[GridPlacement] = []

        for item in self.items:
            if item.start is None:
                continue
            zero_based_start = item.start - 1
            for column in range(zero_based_start, zero_based_start + item.span):
                if occupied[column]:
                    raise ValueError("GridItem placement overlaps another item")
                occupied[column] = True
            placements.append(
                GridPlacement(
                    item=item,
                    row_index=row_index,
                    start_column=item.start,
                    end_column=item.start + item.span - 1,
                )
            )

        for item in self.items:
            if item.start is not None:
                continue
            start_index = self._find_available_range(occupied, item.span)
            if start_index is None:
                raise ValueError(
                    f"GridRow does not have room for item '{item.key}' with span {item.span}"
                )
            for column in range(start_index, start_index + item.span):
                occupied[column] = True
            placements.append(
                GridPlacement(
                    item=item,
                    row_index=row_index,
                    start_column=start_index + 1,
                    end_column=start_index + item.span,
                )
            )

        return tuple(sorted(placements, key=lambda placement: placement.start_column))

    @staticmethod
    def _find_available_range(occupied: list[bool], span: int) -> int | None:
        last_start = GRID_COLUMNS - span
        for start in range(last_start + 1):
            if not any(occupied[start : start + span]):
                return start
        return None


@dataclass(frozen=True, slots=True)
class LayoutBlock:
    """A named block assigned to a logical page region."""

    key: str
    region: PageRegion
    rows: tuple[GridRow, ...]
    margin: Insets = field(default_factory=Insets)
    keep_together: bool = False
    page_break_before: bool = False

    def __post_init__(self) -> None:
        if not self.key.strip():
            raise ValueError("LayoutBlock key cannot be blank")
        if not self.rows:
            raise ValueError("LayoutBlock requires at least one row")

    @classmethod
    def from_rows(
        cls,
        key: str,
        region: PageRegion,
        rows: Iterable[GridRow],
        **kwargs: object,
    ) -> "LayoutBlock":
        return cls(key=key, region=region, rows=tuple(rows), **kwargs)

    def resolve(self) -> tuple[GridPlacement, ...]:
        placements: list[GridPlacement] = []
        for row_number, row in enumerate(self.rows, start=1):
            placements.extend(row.resolve(row_index=row_number))
        return tuple(placements)


@dataclass(frozen=True, slots=True)
class PageLayout:
    """Complete renderer-independent layout for a BEACON document."""

    blocks: tuple[LayoutBlock, ...]
    columns: int = GRID_COLUMNS
    gutter: float = 8.0
    page_margin: Insets = field(
        default_factory=lambda: Insets(top=36.0, right=36.0, bottom=36.0, left=36.0)
    )

    def __post_init__(self) -> None:
        if self.columns != GRID_COLUMNS:
            raise ValueError(f"BEACON layouts require exactly {GRID_COLUMNS} columns")
        if self.gutter < 0:
            raise ValueError("PageLayout gutter cannot be negative")
        block_keys = [block.key for block in self.blocks]
        if len(set(block_keys)) != len(block_keys):
            raise ValueError("LayoutBlock keys must be unique")

    @classmethod
    def from_blocks(cls, blocks: Iterable[LayoutBlock], **kwargs: object) -> "PageLayout":
        return cls(blocks=tuple(blocks), **kwargs)

    def blocks_for_region(self, region: PageRegion) -> tuple[LayoutBlock, ...]:
        return tuple(block for block in self.blocks if block.region == region)

    def resolve(self) -> dict[str, tuple[GridPlacement, ...]]:
        return {block.key: block.resolve() for block in self.blocks}
