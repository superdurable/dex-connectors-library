# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AddSubscriberToFormInput, AddSubscriberToSequenceInput, CreateCustomFieldInput, CreateTagInput, CustomFieldDeletion, CustomFieldIDInput, CustomFieldMetadata, CustomFieldsPage, FormMetadata, FormsPage, GetSubscriberInput, ListCustomFieldsInput, ListFormSubscribersInput, ListFormsInput, ListSequenceSubscribersInput, ListSequencesInput, ListSubscribersInput, ListTagSubscribersInput, ListTagsInput, SequenceMetadata, SequencesPage, SubscriberMetadata, SubscribersPage, TagMetadata, TagRemoval, TagSubscriberInput, TagsPage, UpdateCustomFieldInput, UpsertSubscriberInput
from .definitions import CONNECTOR_ID, ADDED, ADD_SUBSCRIBER_TO_FORM_DEFINITION, ADD_SUBSCRIBER_TO_SEQUENCE_DEFINITION, CREATED, CREATE_CUSTOM_FIELD_DEFINITION, CREATE_TAG_DEFINITION, DEFECT, DELETED, DELETE_CUSTOM_FIELD_DEFINITION, FOUND, GET_SUBSCRIBER_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CUSTOM_FIELDS_DEFINITION, LIST_FORMS_DEFINITION, LIST_FORM_SUBSCRIBERS_DEFINITION, LIST_SEQUENCES_DEFINITION, LIST_SEQUENCE_SUBSCRIBERS_DEFINITION, LIST_SUBSCRIBERS_DEFINITION, LIST_TAGS_DEFINITION, LIST_TAG_SUBSCRIBERS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, REMOVED, REMOVE_TAG_FROM_SUBSCRIBER_DEFINITION, TAGGED, TAG_SUBSCRIBER_DEFINITION, UNCERTAIN, UPDATED, UPDATE_CUSTOM_FIELD_DEFINITION, UPSERTED, UPSERT_SUBSCRIBER_DEFINITION

def list_subscribers_listed(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_subscribers_listed, '__module__', "dex_connectors.kit.kitmock")

def list_subscribers_provider_rejected(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_subscribers_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def list_subscribers_invalid_response(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_subscribers_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def list_subscribers_defect(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_subscribers_defect, '__module__', "dex_connectors.kit.kitmock")

def list_subscribers_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscribersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_subscribers_retry, '__module__', "dex_connectors.kit.kitmock")

def list_subscribers_listed_default() -> Case[SubscribersPage]:
    return Case.branch_result(LISTED, SubscribersPage(subscribers=(SubscriberMetadata(id=204, email_address='alice@example.com', first_name='Alice', state='active'),), has_next_page=False, next_cursor='', per_page=20))

setattr(list_subscribers_listed_default, '__module__', "dex_connectors.kit.kitmock")

def get_subscriber_found(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_subscriber_found, '__module__', "dex_connectors.kit.kitmock")

def get_subscriber_not_found(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_subscriber_not_found, '__module__', "dex_connectors.kit.kitmock")

def get_subscriber_provider_rejected(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_subscriber_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def get_subscriber_invalid_response(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_subscriber_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def get_subscriber_defect(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_subscriber_defect, '__module__', "dex_connectors.kit.kitmock")

def get_subscriber_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriberMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_subscriber_retry, '__module__', "dex_connectors.kit.kitmock")

def get_subscriber_found_default() -> Case[SubscriberMetadata]:
    return Case.branch_result(FOUND, SubscriberMetadata(id=204, email_address='alice@example.com', first_name='Alice', state='active'))

setattr(get_subscriber_found_default, '__module__', "dex_connectors.kit.kitmock")

def upsert_subscriber_upserted(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(UPSERTED, value, failure)

setattr(upsert_subscriber_upserted, '__module__', "dex_connectors.kit.kitmock")

def upsert_subscriber_provider_rejected(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upsert_subscriber_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def upsert_subscriber_invalid_response(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(upsert_subscriber_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def upsert_subscriber_defect(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upsert_subscriber_defect, '__module__', "dex_connectors.kit.kitmock")

def upsert_subscriber_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriberMetadata]:
    return Case.retry(failure, after_seconds)

setattr(upsert_subscriber_retry, '__module__', "dex_connectors.kit.kitmock")

def upsert_subscriber_upserted_default() -> Case[SubscriberMetadata]:
    return Case.branch_result(UPSERTED, SubscriberMetadata(id=204, email_address='alice@example.com', first_name='Alice', state='active'))

setattr(upsert_subscriber_upserted_default, '__module__', "dex_connectors.kit.kitmock")

def list_tags_listed(value: TagsPage, failure: Failure | None = None) -> Case[TagsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_tags_listed, '__module__', "dex_connectors.kit.kitmock")

def list_tags_provider_rejected(value: TagsPage, failure: Failure | None = None) -> Case[TagsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_tags_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def list_tags_invalid_response(value: TagsPage, failure: Failure | None = None) -> Case[TagsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_tags_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def list_tags_defect(value: TagsPage, failure: Failure | None = None) -> Case[TagsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_tags_defect, '__module__', "dex_connectors.kit.kitmock")

def list_tags_retry(failure: Failure, after_seconds: float = 0) -> Case[TagsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_tags_retry, '__module__', "dex_connectors.kit.kitmock")

def list_tags_listed_default() -> Case[TagsPage]:
    return Case.branch_result(LISTED, TagsPage(tags=(TagMetadata(id=12, name='Welcome'),), next_cursor=''))

setattr(list_tags_listed_default, '__module__', "dex_connectors.kit.kitmock")

def create_tag_created(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_tag_created, '__module__', "dex_connectors.kit.kitmock")

def create_tag_provider_rejected(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_tag_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def create_tag_invalid_response(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_tag_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def create_tag_defect(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_tag_defect, '__module__', "dex_connectors.kit.kitmock")

def create_tag_retry(failure: Failure, after_seconds: float = 0) -> Case[TagMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_tag_retry, '__module__', "dex_connectors.kit.kitmock")

def create_tag_created_default() -> Case[TagMetadata]:
    return Case.branch_result(CREATED, TagMetadata(id=12, name='Welcome'))

setattr(create_tag_created_default, '__module__', "dex_connectors.kit.kitmock")

def tag_subscriber_tagged(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(TAGGED, value, failure)

setattr(tag_subscriber_tagged, '__module__', "dex_connectors.kit.kitmock")

def tag_subscriber_not_found(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(tag_subscriber_not_found, '__module__', "dex_connectors.kit.kitmock")

def tag_subscriber_provider_rejected(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(tag_subscriber_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def tag_subscriber_invalid_response(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(tag_subscriber_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def tag_subscriber_defect(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(tag_subscriber_defect, '__module__', "dex_connectors.kit.kitmock")

def tag_subscriber_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriberMetadata]:
    return Case.retry(failure, after_seconds)

setattr(tag_subscriber_retry, '__module__', "dex_connectors.kit.kitmock")

def tag_subscriber_tagged_default() -> Case[SubscriberMetadata]:
    return Case.branch_result(TAGGED, SubscriberMetadata(id=204, email_address='alice@example.com', first_name='Alice', state='active'))

setattr(tag_subscriber_tagged_default, '__module__', "dex_connectors.kit.kitmock")

def remove_tag_from_subscriber_removed(value: TagRemoval, failure: Failure | None = None) -> Case[TagRemoval]:
    return Case.branch_result(REMOVED, value, failure)

setattr(remove_tag_from_subscriber_removed, '__module__', "dex_connectors.kit.kitmock")

def remove_tag_from_subscriber_not_found(value: TagRemoval, failure: Failure | None = None) -> Case[TagRemoval]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(remove_tag_from_subscriber_not_found, '__module__', "dex_connectors.kit.kitmock")

def remove_tag_from_subscriber_provider_rejected(value: TagRemoval, failure: Failure | None = None) -> Case[TagRemoval]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(remove_tag_from_subscriber_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def remove_tag_from_subscriber_invalid_response(value: TagRemoval, failure: Failure | None = None) -> Case[TagRemoval]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(remove_tag_from_subscriber_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def remove_tag_from_subscriber_defect(value: TagRemoval, failure: Failure | None = None) -> Case[TagRemoval]:
    return Case.branch_result(DEFECT, value, failure)

setattr(remove_tag_from_subscriber_defect, '__module__', "dex_connectors.kit.kitmock")

def remove_tag_from_subscriber_retry(failure: Failure, after_seconds: float = 0) -> Case[TagRemoval]:
    return Case.retry(failure, after_seconds)

setattr(remove_tag_from_subscriber_retry, '__module__', "dex_connectors.kit.kitmock")

def remove_tag_from_subscriber_removed_default() -> Case[TagRemoval]:
    return Case.branch_result(REMOVED, TagRemoval(tag_id=12, subscriber_id=204, removed=True))

setattr(remove_tag_from_subscriber_removed_default, '__module__', "dex_connectors.kit.kitmock")

def list_custom_fields_listed(value: CustomFieldsPage, failure: Failure | None = None) -> Case[CustomFieldsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_custom_fields_listed, '__module__', "dex_connectors.kit.kitmock")

def list_custom_fields_provider_rejected(value: CustomFieldsPage, failure: Failure | None = None) -> Case[CustomFieldsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_custom_fields_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def list_custom_fields_invalid_response(value: CustomFieldsPage, failure: Failure | None = None) -> Case[CustomFieldsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_custom_fields_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def list_custom_fields_defect(value: CustomFieldsPage, failure: Failure | None = None) -> Case[CustomFieldsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_custom_fields_defect, '__module__', "dex_connectors.kit.kitmock")

def list_custom_fields_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomFieldsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_custom_fields_retry, '__module__', "dex_connectors.kit.kitmock")

def list_custom_fields_listed_default() -> Case[CustomFieldsPage]:
    return Case.branch_result(LISTED, CustomFieldsPage(custom_fields=(CustomFieldMetadata(id=8, name='ck_field_8_interests', key='interests', label='Interests'),), next_cursor=''))

setattr(list_custom_fields_listed_default, '__module__', "dex_connectors.kit.kitmock")

def create_custom_field_created(value: CustomFieldMetadata, failure: Failure | None = None) -> Case[CustomFieldMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_custom_field_created, '__module__', "dex_connectors.kit.kitmock")

def create_custom_field_provider_rejected(value: CustomFieldMetadata, failure: Failure | None = None) -> Case[CustomFieldMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_custom_field_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def create_custom_field_invalid_response(value: CustomFieldMetadata, failure: Failure | None = None) -> Case[CustomFieldMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_custom_field_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def create_custom_field_defect(value: CustomFieldMetadata, failure: Failure | None = None) -> Case[CustomFieldMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_custom_field_defect, '__module__', "dex_connectors.kit.kitmock")

def create_custom_field_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomFieldMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_custom_field_retry, '__module__', "dex_connectors.kit.kitmock")

def create_custom_field_created_default() -> Case[CustomFieldMetadata]:
    return Case.branch_result(CREATED, CustomFieldMetadata(id=8, name='ck_field_8_interests', key='interests', label='Interests'))

setattr(create_custom_field_created_default, '__module__', "dex_connectors.kit.kitmock")

def update_custom_field_updated(value: CustomFieldMetadata, failure: Failure | None = None) -> Case[CustomFieldMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_custom_field_updated, '__module__', "dex_connectors.kit.kitmock")

def update_custom_field_not_found(value: CustomFieldMetadata, failure: Failure | None = None) -> Case[CustomFieldMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_custom_field_not_found, '__module__', "dex_connectors.kit.kitmock")

def update_custom_field_provider_rejected(value: CustomFieldMetadata, failure: Failure | None = None) -> Case[CustomFieldMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_custom_field_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def update_custom_field_invalid_response(value: CustomFieldMetadata, failure: Failure | None = None) -> Case[CustomFieldMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_custom_field_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def update_custom_field_defect(value: CustomFieldMetadata, failure: Failure | None = None) -> Case[CustomFieldMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_custom_field_defect, '__module__', "dex_connectors.kit.kitmock")

def update_custom_field_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomFieldMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_custom_field_retry, '__module__', "dex_connectors.kit.kitmock")

def update_custom_field_updated_default() -> Case[CustomFieldMetadata]:
    return Case.branch_result(UPDATED, CustomFieldMetadata(id=8, name='ck_field_8_interests', key='interests', label='Interests'))

setattr(update_custom_field_updated_default, '__module__', "dex_connectors.kit.kitmock")

def delete_custom_field_deleted(value: CustomFieldDeletion, failure: Failure | None = None) -> Case[CustomFieldDeletion]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_custom_field_deleted, '__module__', "dex_connectors.kit.kitmock")

def delete_custom_field_not_found(value: CustomFieldDeletion, failure: Failure | None = None) -> Case[CustomFieldDeletion]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_custom_field_not_found, '__module__', "dex_connectors.kit.kitmock")

def delete_custom_field_provider_rejected(value: CustomFieldDeletion, failure: Failure | None = None) -> Case[CustomFieldDeletion]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_custom_field_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def delete_custom_field_invalid_response(value: CustomFieldDeletion, failure: Failure | None = None) -> Case[CustomFieldDeletion]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_custom_field_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def delete_custom_field_defect(value: CustomFieldDeletion, failure: Failure | None = None) -> Case[CustomFieldDeletion]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_custom_field_defect, '__module__', "dex_connectors.kit.kitmock")

def delete_custom_field_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomFieldDeletion]:
    return Case.retry(failure, after_seconds)

setattr(delete_custom_field_retry, '__module__', "dex_connectors.kit.kitmock")

def delete_custom_field_deleted_default() -> Case[CustomFieldDeletion]:
    return Case.branch_result(DELETED, CustomFieldDeletion(custom_field_id=8, deleted=True))

setattr(delete_custom_field_deleted_default, '__module__', "dex_connectors.kit.kitmock")

def list_forms_listed(value: FormsPage, failure: Failure | None = None) -> Case[FormsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_forms_listed, '__module__', "dex_connectors.kit.kitmock")

def list_forms_provider_rejected(value: FormsPage, failure: Failure | None = None) -> Case[FormsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_forms_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def list_forms_invalid_response(value: FormsPage, failure: Failure | None = None) -> Case[FormsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_forms_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def list_forms_defect(value: FormsPage, failure: Failure | None = None) -> Case[FormsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_forms_defect, '__module__', "dex_connectors.kit.kitmock")

def list_forms_retry(failure: Failure, after_seconds: float = 0) -> Case[FormsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_forms_retry, '__module__', "dex_connectors.kit.kitmock")

def list_forms_listed_default() -> Case[FormsPage]:
    return Case.branch_result(LISTED, FormsPage(forms=(FormMetadata(id=53, name='Sign up', type='embed'),), next_cursor=''))

setattr(list_forms_listed_default, '__module__', "dex_connectors.kit.kitmock")

def list_form_subscribers_listed(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_form_subscribers_listed, '__module__', "dex_connectors.kit.kitmock")

def list_form_subscribers_not_found(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_form_subscribers_not_found, '__module__', "dex_connectors.kit.kitmock")

def list_form_subscribers_provider_rejected(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_form_subscribers_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def list_form_subscribers_invalid_response(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_form_subscribers_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def list_form_subscribers_defect(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_form_subscribers_defect, '__module__', "dex_connectors.kit.kitmock")

def list_form_subscribers_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscribersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_form_subscribers_retry, '__module__', "dex_connectors.kit.kitmock")

def list_form_subscribers_listed_default() -> Case[SubscribersPage]:
    return Case.branch_result(LISTED, SubscribersPage(subscribers=(SubscriberMetadata(id=204, email_address='alice@example.com', first_name='Alice', state='active'),), has_next_page=False, next_cursor='', per_page=20))

setattr(list_form_subscribers_listed_default, '__module__', "dex_connectors.kit.kitmock")

def add_subscriber_to_form_added(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(ADDED, value, failure)

setattr(add_subscriber_to_form_added, '__module__', "dex_connectors.kit.kitmock")

def add_subscriber_to_form_not_found(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(add_subscriber_to_form_not_found, '__module__', "dex_connectors.kit.kitmock")

def add_subscriber_to_form_provider_rejected(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(add_subscriber_to_form_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def add_subscriber_to_form_invalid_response(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(add_subscriber_to_form_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def add_subscriber_to_form_defect(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(add_subscriber_to_form_defect, '__module__', "dex_connectors.kit.kitmock")

def add_subscriber_to_form_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriberMetadata]:
    return Case.retry(failure, after_seconds)

setattr(add_subscriber_to_form_retry, '__module__', "dex_connectors.kit.kitmock")

def add_subscriber_to_form_added_default() -> Case[SubscriberMetadata]:
    return Case.branch_result(ADDED, SubscriberMetadata(id=204, email_address='alice@example.com', first_name='Alice', state='active'))

setattr(add_subscriber_to_form_added_default, '__module__', "dex_connectors.kit.kitmock")

def list_sequences_listed(value: SequencesPage, failure: Failure | None = None) -> Case[SequencesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_sequences_listed, '__module__', "dex_connectors.kit.kitmock")

def list_sequences_provider_rejected(value: SequencesPage, failure: Failure | None = None) -> Case[SequencesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_sequences_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def list_sequences_invalid_response(value: SequencesPage, failure: Failure | None = None) -> Case[SequencesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_sequences_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def list_sequences_defect(value: SequencesPage, failure: Failure | None = None) -> Case[SequencesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_sequences_defect, '__module__', "dex_connectors.kit.kitmock")

def list_sequences_retry(failure: Failure, after_seconds: float = 0) -> Case[SequencesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_sequences_retry, '__module__', "dex_connectors.kit.kitmock")

def list_sequences_listed_default() -> Case[SequencesPage]:
    return Case.branch_result(LISTED, SequencesPage(sequences=(SequenceMetadata(id=61, name='Welcome series', active=True, repeat=False),), next_cursor=''))

setattr(list_sequences_listed_default, '__module__', "dex_connectors.kit.kitmock")

def list_sequence_subscribers_listed(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_sequence_subscribers_listed, '__module__', "dex_connectors.kit.kitmock")

def list_sequence_subscribers_not_found(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_sequence_subscribers_not_found, '__module__', "dex_connectors.kit.kitmock")

def list_sequence_subscribers_provider_rejected(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_sequence_subscribers_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def list_sequence_subscribers_invalid_response(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_sequence_subscribers_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def list_sequence_subscribers_defect(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_sequence_subscribers_defect, '__module__', "dex_connectors.kit.kitmock")

def list_sequence_subscribers_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscribersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_sequence_subscribers_retry, '__module__', "dex_connectors.kit.kitmock")

def list_sequence_subscribers_listed_default() -> Case[SubscribersPage]:
    return Case.branch_result(LISTED, SubscribersPage(subscribers=(SubscriberMetadata(id=204, email_address='alice@example.com', first_name='Alice', state='active'),), has_next_page=False, next_cursor='', per_page=20))

setattr(list_sequence_subscribers_listed_default, '__module__', "dex_connectors.kit.kitmock")

def add_subscriber_to_sequence_added(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(ADDED, value, failure)

setattr(add_subscriber_to_sequence_added, '__module__', "dex_connectors.kit.kitmock")

def add_subscriber_to_sequence_not_found(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(add_subscriber_to_sequence_not_found, '__module__', "dex_connectors.kit.kitmock")

def add_subscriber_to_sequence_provider_rejected(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(add_subscriber_to_sequence_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def add_subscriber_to_sequence_uncertain(value: SubscriberMetadata, failure: Failure) -> Case[SubscriberMetadata]:
    return Case.uncertain(value, failure)

setattr(add_subscriber_to_sequence_uncertain, '__module__', "dex_connectors.kit.kitmock")

def add_subscriber_to_sequence_defect(value: SubscriberMetadata, failure: Failure | None = None) -> Case[SubscriberMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(add_subscriber_to_sequence_defect, '__module__', "dex_connectors.kit.kitmock")

def add_subscriber_to_sequence_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriberMetadata]:
    return Case.retry(failure, after_seconds)

setattr(add_subscriber_to_sequence_retry, '__module__', "dex_connectors.kit.kitmock")

def add_subscriber_to_sequence_added_default() -> Case[SubscriberMetadata]:
    return Case.branch_result(ADDED, SubscriberMetadata(id=204, email_address='alice@example.com', first_name='Alice', state='active'))

setattr(add_subscriber_to_sequence_added_default, '__module__', "dex_connectors.kit.kitmock")

def list_tag_subscribers_listed(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_tag_subscribers_listed, '__module__', "dex_connectors.kit.kitmock")

def list_tag_subscribers_not_found(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_tag_subscribers_not_found, '__module__', "dex_connectors.kit.kitmock")

def list_tag_subscribers_provider_rejected(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_tag_subscribers_provider_rejected, '__module__', "dex_connectors.kit.kitmock")

def list_tag_subscribers_invalid_response(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_tag_subscribers_invalid_response, '__module__', "dex_connectors.kit.kitmock")

def list_tag_subscribers_defect(value: SubscribersPage, failure: Failure | None = None) -> Case[SubscribersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_tag_subscribers_defect, '__module__', "dex_connectors.kit.kitmock")

def list_tag_subscribers_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscribersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_tag_subscribers_retry, '__module__', "dex_connectors.kit.kitmock")

def list_tag_subscribers_listed_default() -> Case[SubscribersPage]:
    return Case.branch_result(LISTED, SubscribersPage(subscribers=(SubscriberMetadata(id=204, email_address='alice@example.com', first_name='Alice', state='active'),), has_next_page=False, next_cursor='', per_page=20))

setattr(list_tag_subscribers_listed_default, '__module__', "dex_connectors.kit.kitmock")


class Mock:

    def __init__(self, connection_name: str = "kit") -> None:
        self.list_subscribers_script: Query[ListSubscribersInput, SubscribersPage] = Query(LIST_SUBSCRIBERS_DEFINITION)
        self.list_subscribers_script.default(list_subscribers_listed_default())
        self.get_subscriber_script: Query[GetSubscriberInput, SubscriberMetadata] = Query(GET_SUBSCRIBER_DEFINITION)
        self.get_subscriber_script.default(get_subscriber_found_default())
        self.upsert_subscriber_script: Mutation[UpsertSubscriberInput, SubscriberMetadata] = Mutation(UPSERT_SUBSCRIBER_DEFINITION)
        self.upsert_subscriber_script.default(upsert_subscriber_upserted_default())
        self.list_tags_script: Query[ListTagsInput, TagsPage] = Query(LIST_TAGS_DEFINITION)
        self.list_tags_script.default(list_tags_listed_default())
        self.create_tag_script: Mutation[CreateTagInput, TagMetadata] = Mutation(CREATE_TAG_DEFINITION)
        self.create_tag_script.default(create_tag_created_default())
        self.tag_subscriber_script: Mutation[TagSubscriberInput, SubscriberMetadata] = Mutation(TAG_SUBSCRIBER_DEFINITION)
        self.tag_subscriber_script.default(tag_subscriber_tagged_default())
        self.remove_tag_from_subscriber_script: Mutation[TagSubscriberInput, TagRemoval] = Mutation(REMOVE_TAG_FROM_SUBSCRIBER_DEFINITION)
        self.remove_tag_from_subscriber_script.default(remove_tag_from_subscriber_removed_default())
        self.list_custom_fields_script: Query[ListCustomFieldsInput, CustomFieldsPage] = Query(LIST_CUSTOM_FIELDS_DEFINITION)
        self.list_custom_fields_script.default(list_custom_fields_listed_default())
        self.create_custom_field_script: Mutation[CreateCustomFieldInput, CustomFieldMetadata] = Mutation(CREATE_CUSTOM_FIELD_DEFINITION)
        self.create_custom_field_script.default(create_custom_field_created_default())
        self.update_custom_field_script: Mutation[UpdateCustomFieldInput, CustomFieldMetadata] = Mutation(UPDATE_CUSTOM_FIELD_DEFINITION)
        self.update_custom_field_script.default(update_custom_field_updated_default())
        self.delete_custom_field_script: Mutation[CustomFieldIDInput, CustomFieldDeletion] = Mutation(DELETE_CUSTOM_FIELD_DEFINITION)
        self.delete_custom_field_script.default(delete_custom_field_deleted_default())
        self.list_forms_script: Query[ListFormsInput, FormsPage] = Query(LIST_FORMS_DEFINITION)
        self.list_forms_script.default(list_forms_listed_default())
        self.list_form_subscribers_script: Query[ListFormSubscribersInput, SubscribersPage] = Query(LIST_FORM_SUBSCRIBERS_DEFINITION)
        self.list_form_subscribers_script.default(list_form_subscribers_listed_default())
        self.add_subscriber_to_form_script: Mutation[AddSubscriberToFormInput, SubscriberMetadata] = Mutation(ADD_SUBSCRIBER_TO_FORM_DEFINITION)
        self.add_subscriber_to_form_script.default(add_subscriber_to_form_added_default())
        self.list_sequences_script: Query[ListSequencesInput, SequencesPage] = Query(LIST_SEQUENCES_DEFINITION)
        self.list_sequences_script.default(list_sequences_listed_default())
        self.list_sequence_subscribers_script: Query[ListSequenceSubscribersInput, SubscribersPage] = Query(LIST_SEQUENCE_SUBSCRIBERS_DEFINITION)
        self.list_sequence_subscribers_script.default(list_sequence_subscribers_listed_default())
        self.add_subscriber_to_sequence_script: Mutation[AddSubscriberToSequenceInput, SubscriberMetadata] = Mutation(ADD_SUBSCRIBER_TO_SEQUENCE_DEFINITION)
        self.add_subscriber_to_sequence_script.default(add_subscriber_to_sequence_added_default())
        self.list_tag_subscribers_script: Query[ListTagSubscribersInput, SubscribersPage] = Query(LIST_TAG_SUBSCRIBERS_DEFINITION)
        self.list_tag_subscribers_script.default(list_tag_subscribers_listed_default())
        self._connection = new_connection_with_operations(
            list_subscribers=self.list_subscribers_script,
            get_subscriber=self.get_subscriber_script,
            upsert_subscriber=self.upsert_subscriber_script,
            list_tags=self.list_tags_script,
            create_tag=self.create_tag_script,
            tag_subscriber=self.tag_subscriber_script,
            remove_tag_from_subscriber=self.remove_tag_from_subscriber_script,
            list_custom_fields=self.list_custom_fields_script,
            create_custom_field=self.create_custom_field_script,
            update_custom_field=self.update_custom_field_script,
            delete_custom_field=self.delete_custom_field_script,
            list_forms=self.list_forms_script,
            list_form_subscribers=self.list_form_subscribers_script,
            add_subscriber_to_form=self.add_subscriber_to_form_script,
            list_sequences=self.list_sequences_script,
            list_sequence_subscribers=self.list_sequence_subscribers_script,
            add_subscriber_to_sequence=self.add_subscriber_to_sequence_script,
            list_tag_subscribers=self.list_tag_subscribers_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.kit.kitmock")

__all__ = [
    "Mock",
    "list_subscribers_listed",
    "list_subscribers_provider_rejected",
    "list_subscribers_invalid_response",
    "list_subscribers_defect",
    "list_subscribers_retry",
    "list_subscribers_listed_default",
    "get_subscriber_found",
    "get_subscriber_not_found",
    "get_subscriber_provider_rejected",
    "get_subscriber_invalid_response",
    "get_subscriber_defect",
    "get_subscriber_retry",
    "get_subscriber_found_default",
    "upsert_subscriber_upserted",
    "upsert_subscriber_provider_rejected",
    "upsert_subscriber_invalid_response",
    "upsert_subscriber_defect",
    "upsert_subscriber_retry",
    "upsert_subscriber_upserted_default",
    "list_tags_listed",
    "list_tags_provider_rejected",
    "list_tags_invalid_response",
    "list_tags_defect",
    "list_tags_retry",
    "list_tags_listed_default",
    "create_tag_created",
    "create_tag_provider_rejected",
    "create_tag_invalid_response",
    "create_tag_defect",
    "create_tag_retry",
    "create_tag_created_default",
    "tag_subscriber_tagged",
    "tag_subscriber_not_found",
    "tag_subscriber_provider_rejected",
    "tag_subscriber_invalid_response",
    "tag_subscriber_defect",
    "tag_subscriber_retry",
    "tag_subscriber_tagged_default",
    "remove_tag_from_subscriber_removed",
    "remove_tag_from_subscriber_not_found",
    "remove_tag_from_subscriber_provider_rejected",
    "remove_tag_from_subscriber_invalid_response",
    "remove_tag_from_subscriber_defect",
    "remove_tag_from_subscriber_retry",
    "remove_tag_from_subscriber_removed_default",
    "list_custom_fields_listed",
    "list_custom_fields_provider_rejected",
    "list_custom_fields_invalid_response",
    "list_custom_fields_defect",
    "list_custom_fields_retry",
    "list_custom_fields_listed_default",
    "create_custom_field_created",
    "create_custom_field_provider_rejected",
    "create_custom_field_invalid_response",
    "create_custom_field_defect",
    "create_custom_field_retry",
    "create_custom_field_created_default",
    "update_custom_field_updated",
    "update_custom_field_not_found",
    "update_custom_field_provider_rejected",
    "update_custom_field_invalid_response",
    "update_custom_field_defect",
    "update_custom_field_retry",
    "update_custom_field_updated_default",
    "delete_custom_field_deleted",
    "delete_custom_field_not_found",
    "delete_custom_field_provider_rejected",
    "delete_custom_field_invalid_response",
    "delete_custom_field_defect",
    "delete_custom_field_retry",
    "delete_custom_field_deleted_default",
    "list_forms_listed",
    "list_forms_provider_rejected",
    "list_forms_invalid_response",
    "list_forms_defect",
    "list_forms_retry",
    "list_forms_listed_default",
    "list_form_subscribers_listed",
    "list_form_subscribers_not_found",
    "list_form_subscribers_provider_rejected",
    "list_form_subscribers_invalid_response",
    "list_form_subscribers_defect",
    "list_form_subscribers_retry",
    "list_form_subscribers_listed_default",
    "add_subscriber_to_form_added",
    "add_subscriber_to_form_not_found",
    "add_subscriber_to_form_provider_rejected",
    "add_subscriber_to_form_invalid_response",
    "add_subscriber_to_form_defect",
    "add_subscriber_to_form_retry",
    "add_subscriber_to_form_added_default",
    "list_sequences_listed",
    "list_sequences_provider_rejected",
    "list_sequences_invalid_response",
    "list_sequences_defect",
    "list_sequences_retry",
    "list_sequences_listed_default",
    "list_sequence_subscribers_listed",
    "list_sequence_subscribers_not_found",
    "list_sequence_subscribers_provider_rejected",
    "list_sequence_subscribers_invalid_response",
    "list_sequence_subscribers_defect",
    "list_sequence_subscribers_retry",
    "list_sequence_subscribers_listed_default",
    "add_subscriber_to_sequence_added",
    "add_subscriber_to_sequence_not_found",
    "add_subscriber_to_sequence_provider_rejected",
    "add_subscriber_to_sequence_uncertain",
    "add_subscriber_to_sequence_defect",
    "add_subscriber_to_sequence_retry",
    "add_subscriber_to_sequence_added_default",
    "list_tag_subscribers_listed",
    "list_tag_subscribers_not_found",
    "list_tag_subscribers_provider_rejected",
    "list_tag_subscribers_invalid_response",
    "list_tag_subscribers_defect",
    "list_tag_subscribers_retry",
    "list_tag_subscribers_listed_default",
]
