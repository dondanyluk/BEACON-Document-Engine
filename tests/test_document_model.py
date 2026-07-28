"""Tests for the renderer-independent BEACON document model."""

import unittest

from beacon.core.document import (
    ApprovalStep, ApprovalWorkflow, Document, DocumentMetadata,
    DropdownField, InfoCard, Section, TextField,
)


class DocumentModelTests(unittest.TestCase):
    """Validate document model construction and guardrails."""

    def test_document_can_be_created(self) -> None:
        metadata = DocumentMetadata(
            document_id="ITS-FRM-001", version="1.0",
            classification="Internal Use", owner="Information Technology Services",
        )
        document = Document(
            title="Email Delegation Authorization Request",
            subtitle="Exchange Online Mailbox Permissions",
            metadata=metadata,
            info_cards=(InfoCard(title="Purpose", body="Request mailbox delegation."),),
            sections=(Section.from_fields(
                number=1, title="Requestor Information",
                fields=(TextField(label="First Name", required=True, span=6),
                        TextField(label="Last Name", required=True, span=6)),
            ),),
            approval_workflow=ApprovalWorkflow(steps=(
                ApprovalStep(role="Requestor", action="Submit", order=1),
                ApprovalStep(role="Mailbox Owner", action="Approve", order=2),
                ApprovalStep(role="ITS", action="Complete", order=3),
            )),
        )
        self.assertEqual(document.metadata.document_id, "ITS-FRM-001")
        self.assertEqual(len(document.sections), 1)
        self.assertEqual(document.approval_workflow.ordered_steps[0].role, "Requestor")

    def test_field_span_must_fit_grid(self) -> None:
        with self.assertRaises(ValueError):
            TextField(label="Invalid", span=13)

    def test_dropdown_requires_options(self) -> None:
        with self.assertRaises(ValueError):
            DropdownField(label="Campus")

    def test_duplicate_section_numbers_are_rejected(self) -> None:
        metadata = DocumentMetadata(
            document_id="ITS-FRM-999", version="0.1",
            classification="Internal Use", owner="ITS",
        )
        section = Section(number=1, title="One")
        with self.assertRaises(ValueError):
            Document(title="Test", subtitle="Test Subtitle", metadata=metadata,
                     sections=(section, section))


if __name__ == "__main__":
    unittest.main()
