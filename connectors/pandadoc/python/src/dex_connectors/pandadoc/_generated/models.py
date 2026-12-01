# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# GetDocumentInput selects a document by its non-secret ID.
@dataclass(frozen=True, slots=True)
class GetDocumentInput:
    # DocumentID is the ID returned by PandaDoc when a document is created.
    document_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'documentId'})


setattr(GetDocumentInput, '__module__', 'dex_connectors.pandadoc.models')


# DocumentStatus excludes recipients, fields, tokens, and pricing.
@dataclass(frozen=True, slots=True)
class DocumentStatus:
    # ID is the PandaDoc document ID.
    id: str = ''
    # Name is the document title.
    name: str = ''
    # Status is a PandaDoc document state such as document.completed.
    status: str = ''


setattr(DocumentStatus, '__module__', 'dex_connectors.pandadoc.models')


# ListDocumentsInput selects a page and optional name search.
@dataclass(frozen=True, slots=True)
class ListDocumentsInput:
    # Query matches a document name or reference number; blank lists all.
    query: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Count is the number of documents from 1 to 100; zero selects 50.
    count: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Page starts at 1; zero selects the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListDocumentsInput, '__module__', 'dex_connectors.pandadoc.models')


# DocumentPage contains one search result page.
@dataclass(frozen=True, slots=True)
class DocumentPage:
    # Results is the returned document status list.
    results: tuple[DocumentStatus, ...] = ()
    # Count is the total matching document count.
    count: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'results', _replace_nil_slices(self.results, 1))


DocumentPage.__annotations__['results'] = tuple[DocumentStatus, ...] | None
DocumentPage.__dataclass_fields__['results'].type = tuple[DocumentStatus, ...] | None
setattr(DocumentPage, '__module__', 'dex_connectors.pandadoc.models')


# UpdateDocumentInput renames one draft document.
@dataclass(frozen=True, slots=True)
class UpdateDocumentInput:
    # DocumentID identifies the draft document.
    document_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'documentId'})
    # Name is its replacement name.
    name: str = ''


setattr(UpdateDocumentInput, '__module__', 'dex_connectors.pandadoc.models')


# DocumentAction confirms a document action by its ID.
@dataclass(frozen=True, slots=True)
class DocumentAction:
    # DocumentID identifies the affected document.
    document_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'documentId'})


setattr(DocumentAction, '__module__', 'dex_connectors.pandadoc.models')


# DeleteDocumentInput identifies one document to remove.
@dataclass(frozen=True, slots=True)
class DeleteDocumentInput:
    # DocumentID is the provider document ID.
    document_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'documentId'})


setattr(DeleteDocumentInput, '__module__', 'dex_connectors.pandadoc.models')


# DocumentRecipient assigns a recipient to a template role.
@dataclass(frozen=True, slots=True)
class DocumentRecipient:
    # Email is the recipient's address.
    email: str = ''
    # Role matches a role in the selected template.
    role: str = ''


setattr(DocumentRecipient, '__module__', 'dex_connectors.pandadoc.models')


# CreateDocumentInput creates a document from a workspace template.
@dataclass(frozen=True, slots=True)
class CreateDocumentInput:
    # TemplateID is the ID in a PandaDoc template URL.
    template_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'templateId'})
    # Name is the new document name.
    name: str = ''
    # Recipients assigns at least one email to the template's roles.
    recipients: tuple[DocumentRecipient, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'recipients', _replace_nil_slices(self.recipients, 1))


CreateDocumentInput.__annotations__['recipients'] = tuple[DocumentRecipient, ...] | None
CreateDocumentInput.__dataclass_fields__['recipients'].type = tuple[DocumentRecipient, ...] | None
setattr(CreateDocumentInput, '__module__', 'dex_connectors.pandadoc.models')


# SendDocumentInput sends one draft to its assigned recipients.
@dataclass(frozen=True, slots=True)
class SendDocumentInput:
    # DocumentID identifies a draft document.
    document_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'documentId'})
    # Subject is the optional recipient email subject; blank uses PandaDoc's default.
    subject: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Message is the optional recipient email message; blank uses PandaDoc's default.
    message: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Silent disables recipient notifications when true.
    silent: bool = _dataclass_field(default=False, metadata={'dex_json_omit_default': True})


setattr(SendDocumentInput, '__module__', 'dex_connectors.pandadoc.models')
