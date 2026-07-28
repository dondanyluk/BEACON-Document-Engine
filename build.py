"""BEACON development validation entry point."""

from examples.document_model_demo import build_demo_document
from examples.layout_demo import build_demo_layout


def main() -> None:
    document = build_demo_document()
    document.validate_layout()
    layout = build_demo_layout()
    resolved_layout = layout.resolve()

    print("BEACON validation completed successfully.")
    print(f"Document: {document.metadata.document_id}")
    print(f"Title: {document.title}")
    print(f"Sections: {len(document.sections)}")
    print(f"Layout blocks: {len(layout.blocks)}")
    print(f"Resolved placements: {sum(len(items) for items in resolved_layout.values())}")


if __name__ == "__main__":
    main()
