"""Current BEACON development build entry point."""

from examples.document_model_demo import build_demo_document


def main() -> None:
    document = build_demo_document()
    document.validate_layout()
    print("BEACON document model validated successfully.")
    print(f"Document: {document.metadata.document_id}")
    print(f"Title: {document.title}")
    print(f"Sections: {len(document.sections)}")
    print(f"Info cards: {len(document.info_cards)}")
    if document.approval_workflow is not None:
        print(f"Approval steps: {len(document.approval_workflow.ordered_steps)}")


if __name__ == "__main__":
    main()
