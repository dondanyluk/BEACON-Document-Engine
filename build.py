"""Build the BEACON Email Delegation Word proof of concept."""

from pathlib import Path

from beacon.renderers.word_renderer import WordRenderer
from examples.document_model_demo import build_demo_document
from examples.layout_demo import build_demo_layout


OUTPUT_PATH = Path("output/BEACON_Email_Delegation_POC_v0.1.docx")


def main() -> None:
    """Validate the current models and generate a Word document."""

    document = build_demo_document()
    document.validate_layout()

    layout = build_demo_layout()
    resolved_layout = layout.resolve()

    output = WordRenderer().render(document, OUTPUT_PATH)

    print("BEACON Word build completed successfully.")
    print(f"Document: {document.metadata.document_id}")
    print(f"Sections: {len(document.sections)}")
    print(f"Layout blocks: {len(layout.blocks)}")
    print(
        "Resolved placements: "
        f"{sum(len(items) for items in resolved_layout.values())}"
    )
    print(f"Output: {output.resolve()}")


if __name__ == "__main__":
    main()
