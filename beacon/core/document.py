"""Structured document model for Project BEACON.

This module contains no Word, PDF, or HTML rendering logic. It defines the
renderer-independent objects used to describe a BEACON document.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Iterable, Sequence


class FieldType(StrEnum):
    """Supported field types in a BEACON document."""

    TEXT = "text"
    MULTILINE = "multiline"
    DROPDOWN = "dropdown"
    CHECKBOX = "checkbox"
    DATE = "date"
    SIGNATURE = "signature"


@dataclass(frozen=True, slots=True)
class DocumentMetadata:
    """Identity and lifecycle information displayed on a BEACON document."""

    document_id: str
    version: str
    classification: str
    owner: str
    effective_date: str = ""
    status: str = "Draft"

    def __post_init__(self) -> None:
        required = {
            "document_id": self.document_id,
            "version": self.version,
            "classification": self.classification,
            "owner": self.owner,
        }
        for name, value in required.items():
            if not value.strip():
                raise ValueError(f"{name} cannot be blank")


@dataclass(frozen=True, slots=True)
class InfoCard:
    """Short informational block displayed near the beginning of a document."""

    title: str
    body: str
    icon: str | None = None

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise ValueError("InfoCard title cannot be blank")
        if not self.body.strip():
            raise ValueError("InfoCard body cannot be blank")


@dataclass(frozen=True, slots=True)
class Field:
    """Base definition for a field rendered within a section."""

    label: str
    field_type: FieldType
    required: bool = False
    help_text: str | None = None
    placeholder: str | None = None
    span: int = 12

    def __post_init__(self) -> None:
        if not self.label.strip():
            raise ValueError("Field label cannot be blank")
        if not 1 <= self.span <= 12:
            raise ValueError("Field span must be between 1 and 12")


@dataclass(frozen=True, slots=True)
class TextField(Field):
    """Single-line text input."""

    field_type: FieldType = field(default=FieldType.TEXT, init=False)


@dataclass(frozen=True, slots=True)
class MultilineField(Field):
    """Multi-line text input."""

    rows: int = 4
    field_type: FieldType = field(default=FieldType.MULTILINE, init=False)

    def __post_init__(self) -> None:
        Field.__post_init__(self)
        if self.rows < 2:
            raise ValueError("MultilineField rows must be at least 2")


@dataclass(frozen=True, slots=True)
class DropdownField(Field):
    """Selection field containing one or more options."""

    options: tuple[str, ...] = ()
    field_type: FieldType = field(default=FieldType.DROPDOWN, init=False)

    def __post_init__(self) -> None:
        Field.__post_init__(self)
        if not self.options:
            raise ValueError("DropdownField requires at least one option")
        if any(not option.strip() for option in self.options):
            raise ValueError("DropdownField options cannot be blank")

    @classmethod
    def from_options(cls, label: str, options: Sequence[str], **kwargs: object) -> "DropdownField":
        """Create a dropdown while normalizing a sequence to a tuple."""
        return cls(label=label, options=tuple(options), **kwargs)


@dataclass(frozen=True, slots=True)
class CheckboxField(Field):
    """Checkbox group containing one or more choices."""

    options: tuple[str, ...] = ()
    allow_multiple: bool = True
    field_type: FieldType = field(default=FieldType.CHECKBOX, init=False)

    def __post_init__(self) -> None:
        Field.__post_init__(self)
        if not self.options:
            raise ValueError("CheckboxField requires at least one option")
        if any(not option.strip() for option in self.options):
            raise ValueError("CheckboxField options cannot be blank")


@dataclass(frozen=True, slots=True)
class DateField(Field):
    """Date input field."""

    field_type: FieldType = field(default=FieldType.DATE, init=False)


@dataclass(frozen=True, slots=True)
class SignatureField(Field):
    """Signature and date field."""

    signer_role: str = ""
    field_type: FieldType = field(default=FieldType.SIGNATURE, init=False)

    def __post_init__(self) -> None:
        Field.__post_init__(self)
        if not self.signer_role.strip():
            raise ValueError("SignatureField signer_role cannot be blank")


@dataclass(frozen=True, slots=True)
class ApprovalStep:
    """One step in an approval workflow."""

    role: str
    action: str
    order: int

    def __post_init__(self) -> None:
        if not self.role.strip():
            raise ValueError("ApprovalStep role cannot be blank")
        if not self.action.strip():
            raise ValueError("ApprovalStep action cannot be blank")
        if self.order < 1:
            raise ValueError("ApprovalStep order must be at least 1")


@dataclass(frozen=True, slots=True)
class ApprovalWorkflow:
    """Ordered collection of approval steps."""

    steps: tuple[ApprovalStep, ...]
    title: str = "Approval Workflow"

    def __post_init__(self) -> None:
        if not self.steps:
            raise ValueError("ApprovalWorkflow requires at least one step")
        orders = [step.order for step in self.steps]
        if len(set(orders)) != len(orders):
            raise ValueError("ApprovalStep order values must be unique")

    @property
    def ordered_steps(self) -> tuple[ApprovalStep, ...]:
        """Return workflow steps ordered by their numeric sequence."""
        return tuple(sorted(self.steps, key=lambda step: step.order))


@dataclass(frozen=True, slots=True)
class Section:
    """Numbered section containing fields and optional explanatory text."""

    number: int
    title: str
    fields: tuple[Field, ...] = ()
    description: str | None = None
    internal_only: bool = False

    def __post_init__(self) -> None:
        if self.number < 1:
            raise ValueError("Section number must be at least 1")
        if not self.title.strip():
            raise ValueError("Section title cannot be blank")

    @classmethod
    def from_fields(cls, number: int, title: str, fields: Iterable[Field], **kwargs: object) -> "Section":
        """Create a section while normalizing an iterable to a tuple."""
        return cls(number=number, title=title, fields=tuple(fields), **kwargs)


@dataclass(frozen=True, slots=True)
class Document:
    """Renderer-independent definition of a BEACON document."""

    title: str
    subtitle: str
    metadata: DocumentMetadata
    info_cards: tuple[InfoCard, ...] = ()
    sections: tuple[Section, ...] = ()
    approval_workflow: ApprovalWorkflow | None = None

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise ValueError("Document title cannot be blank")
        if not self.subtitle.strip():
            raise ValueError("Document subtitle cannot be blank")
        section_numbers = [section.number for section in self.sections]
        if len(set(section_numbers)) != len(section_numbers):
            raise ValueError("Section numbers must be unique")

    @property
    def ordered_sections(self) -> tuple[Section, ...]:
        """Return sections ordered by section number."""
        return tuple(sorted(self.sections, key=lambda section: section.number))

    def validate_layout(self) -> None:
        """Validate that all fields conform to the 12-column grid."""
        for section in self.sections:
            for document_field in section.fields:
                if not 1 <= document_field.span <= 12:
                    raise ValueError(
                        f"{section.title}: {document_field.label} has invalid span {document_field.span}"
                    )
