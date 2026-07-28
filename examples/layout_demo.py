"""Demonstrate the BEACON 12-column layout engine."""

from beacon.core.layout import GridItem, GridRow, Insets, LayoutBlock, PageLayout, PageRegion


def build_demo_layout() -> PageLayout:
    return PageLayout.from_blocks((
        LayoutBlock.from_rows(
            key="document_identity",
            region=PageRegion.METADATA,
            rows=(GridRow(items=(
                GridItem(key="document_id", span=3),
                GridItem(key="version", span=2),
                GridItem(key="classification", span=3),
                GridItem(key="owner", span=4),
            )),),
            margin=Insets(bottom=12.0),
            keep_together=True,
        ),
        LayoutBlock.from_rows(
            key="information_cards",
            region=PageRegion.INFORMATION,
            rows=(GridRow(items=(
                GridItem(key="purpose", span=4, min_height=72.0),
                GridItem(key="instructions", span=4, min_height=72.0),
                GridItem(key="submission", span=4, min_height=72.0),
            ), gap=10.0),),
            margin=Insets(bottom=16.0),
            keep_together=True,
        ),
        LayoutBlock.from_rows(
            key="requestor_information",
            region=PageRegion.CONTENT,
            rows=(
                GridRow(items=(GridItem(key="first_name", span=6), GridItem(key="last_name", span=6))),
                GridRow(items=(GridItem(key="employee_id", span=6), GridItem(key="campus", span=6))),
            ),
        ),
    ))


if __name__ == "__main__":
    layout = build_demo_layout()
    for block_key, placements in layout.resolve().items():
        print(f"\n{block_key}")
        for placement in placements:
            print(f"  row {placement.row_index}: {placement.item.key} [{placement.start_column}-{placement.end_column}]")
