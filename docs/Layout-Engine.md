# BEACON Layout Engine

The BEACON Layout Engine provides a renderer-independent 12-column grid.

## Core concepts

- `PageLayout` describes the complete page blueprint.
- `LayoutBlock` assigns rows to a logical page region.
- `GridRow` contains one or more grid items.
- `GridItem` declares a key, span, optional start column, padding, and alignment.
- `GridPlacement` is the resolved column range used by a renderer.

## Grid rules

- The grid always contains 12 columns.
- A field may span from 1 to 12 columns.
- Automatic items are placed left-to-right.
- Explicit placement uses a one-based `start` column.
- Overlap and overflow are rejected before rendering.

Renderers consume resolved placements; they do not decide business layout.
