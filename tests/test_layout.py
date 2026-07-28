"""Tests for the BEACON renderer-independent layout engine."""

import unittest

from beacon.core.layout import GridItem, GridRow, Insets, LayoutBlock, PageLayout, PageRegion


class LayoutEngineTests(unittest.TestCase):
    def test_two_half_width_items_resolve_to_one_row(self) -> None:
        row = GridRow(items=(GridItem(key="first_name", span=6), GridItem(key="last_name", span=6)))
        placements = row.resolve()
        self.assertEqual((placements[0].start_column, placements[0].end_column), (1, 6))
        self.assertEqual((placements[1].start_column, placements[1].end_column), (7, 12))

    def test_explicit_and_automatic_placement_can_mix(self) -> None:
        row = GridRow(items=(
            GridItem(key="right_card", span=4, start=9),
            GridItem(key="left_card", span=4),
            GridItem(key="middle_card", span=4),
        ))
        placements = {placement.item.key: placement for placement in row.resolve()}
        self.assertEqual(placements["left_card"].start_column, 1)
        self.assertEqual(placements["middle_card"].start_column, 5)
        self.assertEqual(placements["right_card"].start_column, 9)

    def test_row_rejects_items_that_do_not_fit(self) -> None:
        row = GridRow(items=(GridItem(key="wide", span=8), GridItem(key="too_wide", span=6)))
        with self.assertRaises(ValueError):
            row.resolve()

    def test_page_layout_resolves_named_blocks(self) -> None:
        layout = PageLayout.from_blocks((
            LayoutBlock.from_rows(
                key="metadata",
                region=PageRegion.METADATA,
                rows=(GridRow(items=(
                    GridItem(key="document_id", span=3),
                    GridItem(key="version", span=3),
                    GridItem(key="owner", span=6),
                )),),
                margin=Insets(bottom=12.0),
            ),
        ))
        resolved = layout.resolve()
        self.assertIn("metadata", resolved)
        self.assertEqual(len(resolved["metadata"]), 3)

    def test_negative_insets_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            Insets(top=-1.0)


if __name__ == "__main__":
    unittest.main()
