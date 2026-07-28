"""Build an in-memory Email Delegation document definition."""

from beacon.core.document import (
    ApprovalStep, ApprovalWorkflow, CheckboxField, DateField, Document,
    DocumentMetadata, DropdownField, InfoCard, MultilineField, Section,
    SignatureField, TextField,
)


def build_demo_document() -> Document:
    """Create the first renderer-independent BEACON form definition."""
    return Document(
        title="EMAIL DELEGATION AUTHORIZATION REQUEST",
        subtitle="Exchange Online Mailbox Permissions",
        metadata=DocumentMetadata(
            document_id="ITS-FRM-001", version="1.0",
            classification="Internal Use", owner="Information Technology Services",
            status="Draft",
        ),
        info_cards=(
            InfoCard(title="Purpose", body="Authorize access to an AVC Exchange Online mailbox."),
            InfoCard(title="Instructions", body="Complete all required fields and obtain owner approval."),
            InfoCard(title="Submission", body="Submit the completed request through the ITS service desk."),
        ),
        sections=(
            Section.from_fields(1, "REQUESTOR INFORMATION", (
                TextField(label="First Name", required=True, span=6),
                TextField(label="Last Name", required=True, span=6),
                TextField(label="AVC ID / Employee ID", required=True, span=6),
                DropdownField.from_options(
                    label="Campus / Location",
                    options=("Lancaster", "Palmdale", "Fox Field"),
                    required=True, span=6,
                ),
            )),
            Section.from_fields(2, "MAILBOX AND ACCESS DETAILS", (
                TextField(label="Mailbox Address", required=True, span=12),
                CheckboxField(label="Requested Permission",
                              options=("Full Access", "Send As", "Send on Behalf"), span=12),
                DateField(label="Access Start Date", span=6),
                DateField(label="Access End Date", span=6),
                MultilineField(label="Business Justification", required=True, rows=5, span=12),
            )),
            Section.from_fields(3, "AUTHORIZATION", (
                SignatureField(label="Requestor Signature", signer_role="Requestor", required=True, span=6),
                SignatureField(label="Mailbox Owner Signature", signer_role="Mailbox Owner", required=True, span=6),
            )),
        ),
        approval_workflow=ApprovalWorkflow(steps=(
            ApprovalStep(role="Requestor", action="Submit request", order=1),
            ApprovalStep(role="Mailbox Owner", action="Approve access", order=2),
            ApprovalStep(role="ITS", action="Implement and close", order=3),
        )),
    )


if __name__ == "__main__":
    document = build_demo_document()
    document.validate_layout()
    print(f"{document.metadata.document_id}: {document.title}")
    print(f"Sections: {len(document.sections)}")
    print(f"Approval steps: {len(document.approval_workflow.ordered_steps)}")
