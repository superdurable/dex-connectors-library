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


# GetStatsInput selects a global email statistics date range.
@dataclass(frozen=True, slots=True)
class GetStatsInput:
    # StartDate is the first day in YYYY-MM-DD format.
    start_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'startDate'})
    # EndDate is the final day in YYYY-MM-DD format; blank means today.
    end_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'endDate', 'dex_json_omit_default': True})


setattr(GetStatsInput, '__module__', 'dex_connectors.sendgrid.models')


# StatsDay gives the requested and delivered counts for one date.
@dataclass(frozen=True, slots=True)
class StatsDay:
    # Date is the reporting date in YYYY-MM-DD format.
    date: str = ''
    # Requests is the number of email requests.
    requests: int = 0
    # Delivered is the number confirmed delivered.
    delivered: int = 0


setattr(StatsDay, '__module__', 'dex_connectors.sendgrid.models')


# StatsOutput contains daily global email statistics.
@dataclass(frozen=True, slots=True)
class StatsOutput:
    # Days is the returned date series.
    days: tuple[StatsDay, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'days', _replace_nil_slices(self.days, 1))


StatsOutput.__annotations__['days'] = tuple[StatsDay, ...] | None
StatsOutput.__dataclass_fields__['days'].type = tuple[StatsDay, ...] | None
setattr(StatsOutput, '__module__', 'dex_connectors.sendgrid.models')


# ListTemplatesInput chooses a page of transactional templates.
@dataclass(frozen=True, slots=True)
class ListTemplatesInput:
    # Generation is dynamic or legacy; blank selects dynamic.
    generation: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PageSize is 1 to 200 templates; zero selects 100.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is the token from the preceding page; blank starts at page one.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListTemplatesInput, '__module__', 'dex_connectors.sendgrid.models')


# Template identifies a transactional template.
@dataclass(frozen=True, slots=True)
class Template:
    # ID is the provider template ID.
    id: str = ''
    # Name is the human-readable template name.
    name: str = ''
    # Generation is legacy or dynamic.
    generation: str = ''


setattr(Template, '__module__', 'dex_connectors.sendgrid.models')


# TemplatesOutput holds the returned template page.
@dataclass(frozen=True, slots=True)
class TemplatesOutput:
    # Templates is the returned page of templates.
    templates: tuple[Template, ...] = ()
    # Count is the provider-reported count; its precise meaning is unverified.
    count: int = 0
    # NextPageToken selects the next page when the provider supplies one.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'templates', _replace_nil_slices(self.templates, 1))


TemplatesOutput.__annotations__['templates'] = tuple[Template, ...] | None
TemplatesOutput.__dataclass_fields__['templates'].type = tuple[Template, ...] | None
setattr(TemplatesOutput, '__module__', 'dex_connectors.sendgrid.models')


# ContactIDInput identifies one marketing contact.
@dataclass(frozen=True, slots=True)
class ContactIDInput:
    # ID is the provider-issued contact ID from SendGrid Marketing > Contacts.
    id: str = ''


setattr(ContactIDInput, '__module__', 'dex_connectors.sendgrid.models')


# Contact is the stable subset of a SendGrid marketing contact.
@dataclass(frozen=True, slots=True)
class Contact:
    # ID is the provider-issued contact ID.
    id: str = ''
    # Email is the contact's primary address, when present.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # FirstName is the contact's given name.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName is the contact's family name.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})


setattr(Contact, '__module__', 'dex_connectors.sendgrid.models')


# SearchContactsInput contains one SGQL search expression.
@dataclass(frozen=True, slots=True)
class SearchContactsInput:
    # Query is a SendGrid Query Language expression, such as email LIKE 'a%'.
    query: str = ''


setattr(SearchContactsInput, '__module__', 'dex_connectors.sendgrid.models')


# SearchContactsOutput contains the provider's bounded result set.
@dataclass(frozen=True, slots=True)
class SearchContactsOutput:
    # Contacts contains at most the first 50 matching contacts.
    contacts: tuple[Contact, ...] = ()
    # Count is the provider-reported matching count.
    count: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'contacts', _replace_nil_slices(self.contacts, 1))


SearchContactsOutput.__annotations__['contacts'] = tuple[Contact, ...] | None
SearchContactsOutput.__dataclass_fields__['contacts'].type = tuple[Contact, ...] | None
setattr(SearchContactsOutput, '__module__', 'dex_connectors.sendgrid.models')


# ListContactsInput bounds the recent sample returned by SendGrid.
@dataclass(frozen=True, slots=True)
class ListContactsInput:
    # Limit is 1 through 50; zero returns the provider's full sample.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListContactsInput, '__module__', 'dex_connectors.sendgrid.models')


# UpsertContactInput supplies a contact's email and changed name fields.
@dataclass(frozen=True, slots=True)
class UpsertContactInput:
    # Email is the contact's primary address and stable upsert identity.
    email: str = ''
    # FirstName sets the given name; blank omits it.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName sets the family name; blank omits it.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})


setattr(UpsertContactInput, '__module__', 'dex_connectors.sendgrid.models')


# ContactJobOutput identifies an asynchronous marketing job.
@dataclass(frozen=True, slots=True)
class ContactJobOutput:
    # JobID is the SendGrid job ID; acceptance does not mean processing finished.
    job_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobId'})


setattr(ContactJobOutput, '__module__', 'dex_connectors.sendgrid.models')


# ListIDInput identifies one static marketing list.
@dataclass(frozen=True, slots=True)
class ListIDInput:
    # ID is the provider-issued ID from SendGrid Marketing > Contacts > Lists.
    id: str = ''


setattr(ListIDInput, '__module__', 'dex_connectors.sendgrid.models')


# MarketingList identifies one static SendGrid contact list.
@dataclass(frozen=True, slots=True)
class MarketingList:
    # ID is the provider-issued list ID.
    id: str = ''
    # Name is the list's display name.
    name: str = ''
    # ContactCount is the provider-reported number of associated contacts.
    contact_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'contactCount'})


setattr(MarketingList, '__module__', 'dex_connectors.sendgrid.models')


# ListListsInput chooses a page of static marketing lists.
@dataclass(frozen=True, slots=True)
class ListListsInput:
    # PageSize is 1 to 1000; zero selects 100.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is the token from the previous page; blank starts at the beginning.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListListsInput, '__module__', 'dex_connectors.sendgrid.models')


# ListListsOutput contains one list page and its next-page token.
@dataclass(frozen=True, slots=True)
class ListListsOutput:
    # Lists contains the returned static lists.
    lists: tuple[MarketingList, ...] = ()
    # Count is the provider-reported total across pages.
    count: int = 0
    # NextPageToken is blank on the final page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'lists', _replace_nil_slices(self.lists, 1))


ListListsOutput.__annotations__['lists'] = tuple[MarketingList, ...] | None
ListListsOutput.__dataclass_fields__['lists'].type = tuple[MarketingList, ...] | None
setattr(ListListsOutput, '__module__', 'dex_connectors.sendgrid.models')


# UpdateListInput names one list and its replacement display name.
@dataclass(frozen=True, slots=True)
class UpdateListInput:
    # ID is the provider-issued list ID.
    id: str = ''
    # Name is the new nonblank display name.
    name: str = ''


setattr(UpdateListInput, '__module__', 'dex_connectors.sendgrid.models')


# DeletedListOutput identifies a removed static list.
@dataclass(frozen=True, slots=True)
class DeletedListOutput:
    # ID is the deleted provider-issued list ID.
    id: str = ''


setattr(DeletedListOutput, '__module__', 'dex_connectors.sendgrid.models')


# CreateListInput names the new SendGrid marketing list.
@dataclass(frozen=True, slots=True)
class CreateListInput:
    # Name is the nonblank list name shown in Marketing > Contacts > Lists.
    name: str = ''


setattr(CreateListInput, '__module__', 'dex_connectors.sendgrid.models')


# SendMailInput describes one transactional email without binary attachments.
@dataclass(frozen=True, slots=True)
class SendMailInput:
    # From is a verified SendGrid sender email address.
    from_: str = _dataclass_field(default='', metadata={'dex_json_name': 'from'})
    # To contains one or more recipient email addresses.
    to: tuple[str, ...] = ()
    # CC contains optional copy recipients.
    cc: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # BCC contains optional blind-copy recipients.
    bcc: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Subject is the nonblank email subject.
    subject: str = ''
    # Text is the plain-text body; blank is allowed when HTML is nonblank.
    text: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # HTML is the HTML body; blank is allowed when Text is nonblank.
    html: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'to', _replace_nil_slices(self.to, 1))


SendMailInput.__annotations__['to'] = tuple[str, ...] | None
SendMailInput.__dataclass_fields__['to'].type = tuple[str, ...] | None
setattr(SendMailInput, '__module__', 'dex_connectors.sendgrid.models')


# SendMailOutput reports that SendGrid accepted the email for delivery.
@dataclass(frozen=True, slots=True)
class SendMailOutput:
    # Accepted means SendGrid returned HTTP 202; it does not prove delivery.
    accepted: bool = False


setattr(SendMailOutput, '__module__', 'dex_connectors.sendgrid.models')
