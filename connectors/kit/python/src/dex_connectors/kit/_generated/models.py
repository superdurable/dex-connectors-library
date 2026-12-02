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


# ListSubscribersInput selects a cursor page of up to 1000 subscribers.
@dataclass(frozen=True, slots=True)
class ListSubscribersInput:
    # After is the previous page's end cursor; blank starts from the first page.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PerPage is the maximum count; zero defaults to 20.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListSubscribersInput, '__module__', 'dex_connectors.kit.models')


# SubscriberMetadata contains subscriber identity without custom fields.
@dataclass(frozen=True, slots=True)
class SubscriberMetadata:
    # ID is Kit's stable numeric subscriber ID.
    id: int = 0
    # EmailAddress is the subscriber email address.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress'})
    # FirstName is the given name, when present.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # State is Kit's current subscriber lifecycle state.
    state: str = ''


setattr(SubscriberMetadata, '__module__', 'dex_connectors.kit.models')


# SubscribersPage contains one cursor page of subscriber metadata.
@dataclass(frozen=True, slots=True)
class SubscribersPage:
    # Subscribers contains the returned subscriber records.
    subscribers: tuple[SubscriberMetadata, ...] = ()
    # HasNextPage reports whether the end cursor can fetch another page.
    has_next_page: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasNextPage'})
    # NextCursor is the next page cursor when HasNextPage is true.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})
    # PerPage is the requested maximum count.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'subscribers', _replace_nil_slices(self.subscribers, 1))


SubscribersPage.__annotations__['subscribers'] = tuple[SubscriberMetadata, ...] | None
SubscribersPage.__dataclass_fields__['subscribers'].type = tuple[SubscriberMetadata, ...] | None
setattr(SubscribersPage, '__module__', 'dex_connectors.kit.models')


# GetSubscriberInput selects one numeric Kit subscriber ID.
@dataclass(frozen=True, slots=True)
class GetSubscriberInput:
    # SubscriberID is the ID from a subscriber page or API.
    subscriber_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'subscriberId'})


setattr(GetSubscriberInput, '__module__', 'dex_connectors.kit.models')


# UpsertSubscriberInput identifies a subscriber by email and sets its first name.
@dataclass(frozen=True, slots=True)
class UpsertSubscriberInput:
    # EmailAddress is the subscriber's email identity.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress'})
    # FirstName is the subscriber's replacement first name.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})


setattr(UpsertSubscriberInput, '__module__', 'dex_connectors.kit.models')


# ListTagsInput selects a cursor page of tags.
@dataclass(frozen=True, slots=True)
class ListTagsInput:
    # PerPage bounds the page size; zero uses 20.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})
    # After is the prior page's opaque end cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListTagsInput, '__module__', 'dex_connectors.kit.models')


# TagMetadata is a Kit tag's ID and non-secret name.
@dataclass(frozen=True, slots=True)
class TagMetadata:
    # ID is the stable numeric tag ID.
    id: int = 0
    # Name is the tag's display name.
    name: str = ''


setattr(TagMetadata, '__module__', 'dex_connectors.kit.models')


# TagsPage is one cursor page of tag metadata.
@dataclass(frozen=True, slots=True)
class TagsPage:
    # Tags are the tags returned by Kit.
    tags: tuple[TagMetadata, ...] = ()
    # NextCursor is nonempty when another page exists.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'tags', _replace_nil_slices(self.tags, 1))


TagsPage.__annotations__['tags'] = tuple[TagMetadata, ...] | None
TagsPage.__dataclass_fields__['tags'].type = tuple[TagMetadata, ...] | None
setattr(TagsPage, '__module__', 'dex_connectors.kit.models')


# CreateTagInput names the tag to create or reuse.
@dataclass(frozen=True, slots=True)
class CreateTagInput:
    # Name is the nonempty case-insensitive tag identity.
    name: str = ''


setattr(CreateTagInput, '__module__', 'dex_connectors.kit.models')


# TagSubscriberInput identifies an existing tag and subscriber.
@dataclass(frozen=True, slots=True)
class TagSubscriberInput:
    # TagID is the numeric tag ID from Kit.
    tag_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'tagId'})
    # SubscriberID is the numeric subscriber ID from Kit.
    subscriber_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'subscriberId'})


setattr(TagSubscriberInput, '__module__', 'dex_connectors.kit.models')


# TagRemoval confirms removal of one tag association.
@dataclass(frozen=True, slots=True)
class TagRemoval:
    # TagID is the affected tag ID.
    tag_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'tagId'})
    # SubscriberID is the affected subscriber ID.
    subscriber_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'subscriberId'})
    # Removed reports provider acceptance.
    removed: bool = False


setattr(TagRemoval, '__module__', 'dex_connectors.kit.models')


# ListCustomFieldsInput selects one cursor page of custom fields.
@dataclass(frozen=True, slots=True)
class ListCustomFieldsInput:
    # PerPage bounds the page size; zero uses 20.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})
    # After is the prior page's opaque end cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListCustomFieldsInput, '__module__', 'dex_connectors.kit.models')


# CustomFieldMetadata contains a field's stable identity and display label.
@dataclass(frozen=True, slots=True)
class CustomFieldMetadata:
    # ID is Kit's numeric custom-field ID.
    id: int = 0
    # Name is the stable HTML form field name.
    name: str = ''
    # Key is the personalization key, which can change after a label update.
    key: str = ''
    # Label is the human-readable field label.
    label: str = ''


setattr(CustomFieldMetadata, '__module__', 'dex_connectors.kit.models')


# CustomFieldsPage contains one cursor page of custom fields.
@dataclass(frozen=True, slots=True)
class CustomFieldsPage:
    # CustomFields are the returned field definitions.
    custom_fields: tuple[CustomFieldMetadata, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'customFields'})
    # NextCursor is nonempty when another page exists.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'custom_fields', _replace_nil_slices(self.custom_fields, 1))


CustomFieldsPage.__annotations__['custom_fields'] = tuple[CustomFieldMetadata, ...] | None
CustomFieldsPage.__dataclass_fields__['custom_fields'].type = tuple[CustomFieldMetadata, ...] | None
setattr(CustomFieldsPage, '__module__', 'dex_connectors.kit.models')


# CreateCustomFieldInput names the field to create or reuse.
@dataclass(frozen=True, slots=True)
class CreateCustomFieldInput:
    # Label is the unique, non-empty field label.
    label: str = ''


setattr(CreateCustomFieldInput, '__module__', 'dex_connectors.kit.models')


# UpdateCustomFieldInput replaces a field's label.
@dataclass(frozen=True, slots=True)
class UpdateCustomFieldInput:
    # CustomFieldID is Kit's numeric custom-field ID.
    custom_field_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'customFieldId'})
    # Label is the replacement non-empty field label.
    label: str = ''


setattr(UpdateCustomFieldInput, '__module__', 'dex_connectors.kit.models')


# CustomFieldIDInput identifies one custom field by numeric ID.
@dataclass(frozen=True, slots=True)
class CustomFieldIDInput:
    # CustomFieldID is Kit's numeric custom-field ID.
    custom_field_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'customFieldId'})


setattr(CustomFieldIDInput, '__module__', 'dex_connectors.kit.models')


# CustomFieldDeletion confirms deletion of one custom field.
@dataclass(frozen=True, slots=True)
class CustomFieldDeletion:
    # CustomFieldID is the deleted field ID.
    custom_field_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'customFieldId'})
    # Deleted reports Kit's acceptance of deletion.
    deleted: bool = False


setattr(CustomFieldDeletion, '__module__', 'dex_connectors.kit.models')


# ListFormsInput selects a cursor page of Kit forms.
@dataclass(frozen=True, slots=True)
class ListFormsInput:
    # PerPage bounds the page size; zero uses 20.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})
    # After is the prior page's opaque end cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListFormsInput, '__module__', 'dex_connectors.kit.models')


# FormMetadata contains a form's stable ID, name, and type.
@dataclass(frozen=True, slots=True)
class FormMetadata:
    # ID is the numeric Kit form ID.
    id: int = 0
    # Name is the display name.
    name: str = ''
    # Type distinguishes embedded forms and hosted landing pages.
    type: str = ''


setattr(FormMetadata, '__module__', 'dex_connectors.kit.models')


# FormsPage contains one cursor page of Kit forms.
@dataclass(frozen=True, slots=True)
class FormsPage:
    # Forms are the returned forms.
    forms: tuple[FormMetadata, ...] = ()
    # NextCursor is nonempty when another page exists.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'forms', _replace_nil_slices(self.forms, 1))


FormsPage.__annotations__['forms'] = tuple[FormMetadata, ...] | None
FormsPage.__dataclass_fields__['forms'].type = tuple[FormMetadata, ...] | None
setattr(FormsPage, '__module__', 'dex_connectors.kit.models')


# ListFormSubscribersInput selects a cursor page of one form's subscribers.
@dataclass(frozen=True, slots=True)
class ListFormSubscribersInput:
    # FormID is the numeric Kit form ID.
    form_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'formId'})
    # PerPage bounds the page size; zero uses 20.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})
    # After is the prior page's opaque end cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListFormSubscribersInput, '__module__', 'dex_connectors.kit.models')


# AddSubscriberToFormInput identifies a form, subscriber, and signup referrer.
@dataclass(frozen=True, slots=True)
class AddSubscriberToFormInput:
    # FormID is the numeric Kit form ID.
    form_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'formId'})
    # SubscriberID is an existing subscriber's numeric ID.
    subscriber_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'subscriberId'})
    # Referrer is the absolute HTTP(S) URL where the signup originated.
    referrer: str = ''


setattr(AddSubscriberToFormInput, '__module__', 'dex_connectors.kit.models')


# ListSequencesInput selects a cursor page of Kit sequences.
@dataclass(frozen=True, slots=True)
class ListSequencesInput:
    # PerPage bounds the page size; zero uses 20.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})
    # After is the prior page's opaque end cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListSequencesInput, '__module__', 'dex_connectors.kit.models')


# SequenceMetadata contains a sequence's identity and delivery settings.
@dataclass(frozen=True, slots=True)
class SequenceMetadata:
    # ID is the numeric Kit sequence ID.
    id: int = 0
    # Name is the display name.
    name: str = ''
    # Active reports whether the sequence currently delivers.
    active: bool = False
    # Repeat reports whether subscribers may re-enter after completion.
    repeat: bool = False


setattr(SequenceMetadata, '__module__', 'dex_connectors.kit.models')


# SequencesPage contains one cursor page of Kit sequences.
@dataclass(frozen=True, slots=True)
class SequencesPage:
    # Sequences are the returned sequences.
    sequences: tuple[SequenceMetadata, ...] = ()
    # NextCursor is nonempty when another page exists.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'sequences', _replace_nil_slices(self.sequences, 1))


SequencesPage.__annotations__['sequences'] = tuple[SequenceMetadata, ...] | None
SequencesPage.__dataclass_fields__['sequences'].type = tuple[SequenceMetadata, ...] | None
setattr(SequencesPage, '__module__', 'dex_connectors.kit.models')


# ListSequenceSubscribersInput selects a cursor page of one sequence's subscribers.
@dataclass(frozen=True, slots=True)
class ListSequenceSubscribersInput:
    # SequenceID is the numeric Kit sequence ID.
    sequence_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sequenceId'})
    # PerPage bounds the page size; zero uses 20.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})
    # After is the prior page's opaque end cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListSequenceSubscribersInput, '__module__', 'dex_connectors.kit.models')


# AddSubscriberToSequenceInput identifies a sequence and existing subscriber.
@dataclass(frozen=True, slots=True)
class AddSubscriberToSequenceInput:
    # SequenceID is the numeric Kit sequence ID.
    sequence_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'sequenceId'})
    # SubscriberID is an existing subscriber's numeric ID.
    subscriber_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'subscriberId'})


setattr(AddSubscriberToSequenceInput, '__module__', 'dex_connectors.kit.models')


# ListTagSubscribersInput selects a cursor page of subscribers with a tag.
@dataclass(frozen=True, slots=True)
class ListTagSubscribersInput:
    # TagID is the numeric Kit tag ID.
    tag_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'tagId'})
    # PerPage bounds the page size; zero uses 20.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})
    # After is the prior page's opaque end cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListTagSubscribersInput, '__module__', 'dex_connectors.kit.models')
