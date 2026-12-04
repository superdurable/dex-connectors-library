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


# GetSignatureRequestInput selects a signature request by its non-secret ID.
@dataclass(frozen=True, slots=True)
class GetSignatureRequestInput:
    # SignatureRequestID is the identifier returned when Dropbox Sign creates the request.
    signature_request_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'signatureRequestId'})


setattr(GetSignatureRequestInput, '__module__', 'dex_connectors.dropbox_sign.models')


# SignatureRequestStatus excludes signer identities, document contents, and custom fields.
@dataclass(frozen=True, slots=True)
class SignatureRequestStatus:
    # ID is the Dropbox Sign signature-request ID.
    id: str = ''
    # Title is the signature-request title.
    title: str = ''
    # IsComplete reports whether all required signatures are complete.
    is_complete: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isComplete'})
    # IsDeclined reports whether a signer declined the request.
    is_declined: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isDeclined'})
    # HasError reports a provider-side request error.
    has_error: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasError'})


setattr(SignatureRequestStatus, '__module__', 'dex_connectors.dropbox_sign.models')


# ListSignatureRequestsInput selects a bounded page of accessible requests.
@dataclass(frozen=True, slots=True)
class ListSignatureRequestsInput:
    # Page is one-based; zero selects the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PageSize is from 1 to 100; zero selects 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Query is an optional Dropbox Sign search expression, up to 1000 characters.
    query: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListSignatureRequestsInput, '__module__', 'dex_connectors.dropbox_sign.models')


# SignatureRequestPage contains titles and statuses without signer or document data.
@dataclass(frozen=True, slots=True)
class SignatureRequestPage:
    # Requests contains the selected request identities and statuses.
    requests: tuple[SignatureRequestStatus, ...] = ()
    # Page is the one-based page returned by Dropbox Sign.
    page: int = 0
    # TotalPages is the reported number of pages.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPages'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'requests', _replace_nil_slices(self.requests, 1))


SignatureRequestPage.__annotations__['requests'] = tuple[SignatureRequestStatus, ...] | None
SignatureRequestPage.__dataclass_fields__['requests'].type = tuple[SignatureRequestStatus, ...] | None
setattr(SignatureRequestPage, '__module__', 'dex_connectors.dropbox_sign.models')


# SignatureRequestSigner identifies one person asked to sign a document.
@dataclass(frozen=True, slots=True)
class SignatureRequestSigner:
    # EmailAddress is the signer's email address.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress'})
    # Name is the signer's display name.
    name: str = ''
    # Role is the exact template signer role; leave blank for a direct request.
    role: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(SignatureRequestSigner, '__module__', 'dex_connectors.dropbox_sign.models')


# SendSignatureRequestInput supplies public document URLs and signers.
@dataclass(frozen=True, slots=True)
class SendSignatureRequestInput:
    # FileURLs are public HTTPS document URLs without credentials or query tokens.
    file_urls: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'fileUrls'})
    # Signers are the people who must sign.
    signers: tuple[SignatureRequestSigner, ...] = ()
    # Title is the request title, up to 255 characters.
    title: str = ''
    # Subject is the optional signer email subject, up to 255 characters.
    subject: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Message is the optional signer email text, up to 5000 characters.
    message: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # TestMode sends a nonbinding test request when true.
    test_mode: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'testMode', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'file_urls', _replace_nil_slices(self.file_urls, 1))
        object.__setattr__(self, 'signers', _replace_nil_slices(self.signers, 1))


SendSignatureRequestInput.__annotations__['file_urls'] = tuple[str, ...] | None
SendSignatureRequestInput.__dataclass_fields__['file_urls'].type = tuple[str, ...] | None
SendSignatureRequestInput.__annotations__['signers'] = tuple[SignatureRequestSigner, ...] | None
SendSignatureRequestInput.__dataclass_fields__['signers'].type = tuple[SignatureRequestSigner, ...] | None
setattr(SendSignatureRequestInput, '__module__', 'dex_connectors.dropbox_sign.models')


# SendSignatureRequestWithTemplateInput selects templates and signer roles.
@dataclass(frozen=True, slots=True)
class SendSignatureRequestWithTemplateInput:
    # TemplateIDs are accessible template IDs in document order.
    template_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'templateIds'})
    # Signers assign one name and email to each required template role.
    signers: tuple[SignatureRequestSigner, ...] = ()
    # Title is the optional request title, up to 255 characters.
    title: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Subject is the optional signer email subject, up to 255 characters.
    subject: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Message is the optional signer email text, up to 5000 characters.
    message: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # TestMode sends a nonbinding test request when true.
    test_mode: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'testMode', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'template_ids', _replace_nil_slices(self.template_ids, 1))
        object.__setattr__(self, 'signers', _replace_nil_slices(self.signers, 1))


SendSignatureRequestWithTemplateInput.__annotations__['template_ids'] = tuple[str, ...] | None
SendSignatureRequestWithTemplateInput.__dataclass_fields__['template_ids'].type = tuple[str, ...] | None
SendSignatureRequestWithTemplateInput.__annotations__['signers'] = tuple[SignatureRequestSigner, ...] | None
SendSignatureRequestWithTemplateInput.__dataclass_fields__['signers'].type = tuple[SignatureRequestSigner, ...] | None
setattr(SendSignatureRequestWithTemplateInput, '__module__', 'dex_connectors.dropbox_sign.models')


# CancellationQueued reports that Dropbox Sign accepted a cancellation job.
@dataclass(frozen=True, slots=True)
class CancellationQueued:
    # SignatureRequestID is the selected request ID.
    signature_request_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'signatureRequestId'})
    # Queued means the provider accepted the job, not that cancellation completed.
    queued: bool = False


setattr(CancellationQueued, '__module__', 'dex_connectors.dropbox_sign.models')


# RemindSignatureRequestInput selects one request and signer for an email reminder.
@dataclass(frozen=True, slots=True)
class RemindSignatureRequestInput:
    # SignatureRequestID is the open request ID.
    signature_request_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'signatureRequestId'})
    # EmailAddress is the signer's email address.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress'})


setattr(RemindSignatureRequestInput, '__module__', 'dex_connectors.dropbox_sign.models')


# UpdateSignerNameInput selects one signer and their replacement display name.
@dataclass(frozen=True, slots=True)
class UpdateSignerNameInput:
    # SignatureRequestID is the request being updated.
    signature_request_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'signatureRequestId'})
    # SignatureID is the signer identity from Dropbox Sign.
    signature_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'signatureId'})
    # Name is the replacement signer display name.
    name: str = ''


setattr(UpdateSignerNameInput, '__module__', 'dex_connectors.dropbox_sign.models')


# UpdatedSignerName confirms Dropbox Sign accepted a replacement name.
@dataclass(frozen=True, slots=True)
class UpdatedSignerName:
    # SignatureRequestID is the updated request ID.
    signature_request_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'signatureRequestId'})
    # Updated is true when Dropbox Sign accepted the replacement.
    updated: bool = False


setattr(UpdatedSignerName, '__module__', 'dex_connectors.dropbox_sign.models')


# ListTemplatesInput selects one bounded page of accessible templates.
@dataclass(frozen=True, slots=True)
class ListTemplatesInput:
    # Page is one-based; zero selects the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PageSize is from 1 to 100; zero selects 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Query is an optional search expression, up to 1000 characters.
    query: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListTemplatesInput, '__module__', 'dex_connectors.dropbox_sign.models')


# TemplateMetadata contains the fields needed to select a template and assign signers.
@dataclass(frozen=True, slots=True)
class TemplateMetadata:
    # ID is the provider template ID.
    id: str = ''
    # Title is the private template title.
    title: str = ''
    # SignerRoles are role names required when sending with this template.
    signer_roles: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'signerRoles'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'signer_roles', _replace_nil_slices(self.signer_roles, 1))


TemplateMetadata.__annotations__['signer_roles'] = tuple[str, ...] | None
TemplateMetadata.__dataclass_fields__['signer_roles'].type = tuple[str, ...] | None
setattr(TemplateMetadata, '__module__', 'dex_connectors.dropbox_sign.models')


# TemplatesPage contains one page of accessible templates.
@dataclass(frozen=True, slots=True)
class TemplatesPage:
    # Templates contains IDs, titles, and signer roles.
    templates: tuple[TemplateMetadata, ...] = ()
    # Page is the one-based returned page number.
    page: int = 0
    # TotalPages is the number of available pages.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPages'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'templates', _replace_nil_slices(self.templates, 1))


TemplatesPage.__annotations__['templates'] = tuple[TemplateMetadata, ...] | None
TemplatesPage.__dataclass_fields__['templates'].type = tuple[TemplateMetadata, ...] | None
setattr(TemplatesPage, '__module__', 'dex_connectors.dropbox_sign.models')


# TemplateIdentityInput selects one template by provider ID.
@dataclass(frozen=True, slots=True)
class TemplateIdentityInput:
    # TemplateID is an ID returned by ListTemplates.
    template_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'templateId'})


setattr(TemplateIdentityInput, '__module__', 'dex_connectors.dropbox_sign.models')


# DeletedTemplate confirms a template is absent.
@dataclass(frozen=True, slots=True)
class DeletedTemplate:
    # TemplateID is the selected template ID.
    template_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'templateId'})
    # Deleted is true after deletion or confirmed absence.
    deleted: bool = False


setattr(DeletedTemplate, '__module__', 'dex_connectors.dropbox_sign.models')
