# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ActivitiesPage, ActivityMetadata, ContactListMetadata, ContactListsPage, ContactMetadata, ContactsPage, CreateContactInput, CreateContactListInput, CreateSegmentInput, DeleteContactInput, DeleteContactListInput, DeleteContactListOutput, DeleteContactOutput, DeleteSegmentInput, DeleteSegmentOutput, GetActivityInput, GetContactInput, GetContactListInput, GetSegmentInput, ListActivitiesInput, ListContactListsInput, ListContactsInput, ListSegmentsInput, SegmentMetadata, SegmentsPage, UpdateContactInput, UpdateContactListInput, UpdateSegmentInput
from .definitions import CONNECTOR_ID, ACCEPTED, ALREADY_EXISTS, CREATED, CREATE_CONTACT_DEFINITION, CREATE_CONTACT_LIST_DEFINITION, CREATE_SEGMENT_DEFINITION, DEFECT, DELETED, DELETE_CONTACT_DEFINITION, DELETE_CONTACT_LIST_DEFINITION, DELETE_SEGMENT_DEFINITION, FOUND, GET_ACTIVITY_DEFINITION, GET_CONTACT_DEFINITION, GET_CONTACT_LIST_DEFINITION, GET_SEGMENT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ACTIVITIES_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_CONTACT_LISTS_DEFINITION, LIST_SEGMENTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_CONTACT_DEFINITION, UPDATE_CONTACT_LIST_DEFINITION, UPDATE_SEGMENT_DEFINITION

def get_segment_found(value: SegmentMetadata, failure: Failure | None = None) -> Case[SegmentMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_segment_found, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_segment_not_found(value: SegmentMetadata, failure: Failure | None = None) -> Case[SegmentMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_segment_not_found, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_segment_provider_rejected(value: SegmentMetadata, failure: Failure | None = None) -> Case[SegmentMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_segment_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_segment_invalid_response(value: SegmentMetadata, failure: Failure | None = None) -> Case[SegmentMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_segment_invalid_response, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_segment_defect(value: SegmentMetadata, failure: Failure | None = None) -> Case[SegmentMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_segment_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_segment_retry(failure: Failure, after_seconds: float = 0) -> Case[SegmentMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_segment_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_segment_found_default() -> Case[SegmentMetadata]:
    return Case.branch_result(FOUND, SegmentMetadata(segment_id=30, name='Recent readers', segment_criteria='{"version":"1.0.0","criteria":{"type":"and","group":[]}}'))

setattr(get_segment_found_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_segments_listed(value: SegmentsPage, failure: Failure | None = None) -> Case[SegmentsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_segments_listed, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_segments_provider_rejected(value: SegmentsPage, failure: Failure | None = None) -> Case[SegmentsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_segments_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_segments_invalid_response(value: SegmentsPage, failure: Failure | None = None) -> Case[SegmentsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_segments_invalid_response, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_segments_defect(value: SegmentsPage, failure: Failure | None = None) -> Case[SegmentsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_segments_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_segments_retry(failure: Failure, after_seconds: float = 0) -> Case[SegmentsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_segments_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_segments_listed_default() -> Case[SegmentsPage]:
    return Case.branch_result(LISTED, SegmentsPage(segments=(SegmentMetadata(segment_id=30, name='Recent readers'),)))

setattr(list_segments_listed_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_segment_created(value: SegmentMetadata, failure: Failure | None = None) -> Case[SegmentMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_segment_created, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_segment_uncertain(value: SegmentMetadata, failure: Failure) -> Case[SegmentMetadata]:
    return Case.uncertain(value, failure)

setattr(create_segment_uncertain, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_segment_already_exists(value: SegmentMetadata, failure: Failure | None = None) -> Case[SegmentMetadata]:
    return Case.branch_result(ALREADY_EXISTS, value, failure)

setattr(create_segment_already_exists, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_segment_provider_rejected(value: SegmentMetadata, failure: Failure | None = None) -> Case[SegmentMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_segment_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_segment_defect(value: SegmentMetadata, failure: Failure | None = None) -> Case[SegmentMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_segment_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_segment_retry(failure: Failure, after_seconds: float = 0) -> Case[SegmentMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_segment_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_segment_created_default() -> Case[SegmentMetadata]:
    return Case.branch_result(CREATED, SegmentMetadata(segment_id=30, name='Recent readers', segment_criteria='{"version":"1.0.0","criteria":{"type":"and","group":[]}}'))

setattr(create_segment_created_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_segment_updated(value: SegmentMetadata, failure: Failure | None = None) -> Case[SegmentMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_segment_updated, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_segment_not_found(value: SegmentMetadata, failure: Failure | None = None) -> Case[SegmentMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_segment_not_found, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_segment_provider_rejected(value: SegmentMetadata, failure: Failure | None = None) -> Case[SegmentMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_segment_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_segment_invalid_response(value: SegmentMetadata, failure: Failure | None = None) -> Case[SegmentMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_segment_invalid_response, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_segment_defect(value: SegmentMetadata, failure: Failure | None = None) -> Case[SegmentMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_segment_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_segment_retry(failure: Failure, after_seconds: float = 0) -> Case[SegmentMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_segment_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_segment_updated_default() -> Case[SegmentMetadata]:
    return Case.branch_result(UPDATED, SegmentMetadata(segment_id=30, name='Recent readers', segment_criteria='{"version":"1.0.0","criteria":{"type":"and","group":[]}}'))

setattr(update_segment_updated_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_segment_deleted(value: DeleteSegmentOutput, failure: Failure | None = None) -> Case[DeleteSegmentOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_segment_deleted, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_segment_not_found(value: DeleteSegmentOutput, failure: Failure | None = None) -> Case[DeleteSegmentOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_segment_not_found, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_segment_provider_rejected(value: DeleteSegmentOutput, failure: Failure | None = None) -> Case[DeleteSegmentOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_segment_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_segment_defect(value: DeleteSegmentOutput, failure: Failure | None = None) -> Case[DeleteSegmentOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_segment_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_segment_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteSegmentOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_segment_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_segment_deleted_default() -> Case[DeleteSegmentOutput]:
    return Case.branch_result(DELETED, DeleteSegmentOutput(segment_id=30))

setattr(delete_segment_deleted_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_activity_found(value: ActivityMetadata, failure: Failure | None = None) -> Case[ActivityMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_activity_found, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_activity_not_found(value: ActivityMetadata, failure: Failure | None = None) -> Case[ActivityMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_activity_not_found, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_activity_provider_rejected(value: ActivityMetadata, failure: Failure | None = None) -> Case[ActivityMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_activity_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_activity_invalid_response(value: ActivityMetadata, failure: Failure | None = None) -> Case[ActivityMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_activity_invalid_response, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_activity_defect(value: ActivityMetadata, failure: Failure | None = None) -> Case[ActivityMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_activity_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_activity_retry(failure: Failure, after_seconds: float = 0) -> Case[ActivityMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_activity_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_activity_found_default() -> Case[ActivityMetadata]:
    return Case.branch_result(FOUND, ActivityMetadata(activity_id='3d72da26-2115-11ea-9216-fa163e6b01c0', state='completed', percent_done=100))

setattr(get_activity_found_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_activities_listed(value: ActivitiesPage, failure: Failure | None = None) -> Case[ActivitiesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_activities_listed, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_activities_provider_rejected(value: ActivitiesPage, failure: Failure | None = None) -> Case[ActivitiesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_activities_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_activities_invalid_response(value: ActivitiesPage, failure: Failure | None = None) -> Case[ActivitiesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_activities_invalid_response, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_activities_defect(value: ActivitiesPage, failure: Failure | None = None) -> Case[ActivitiesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_activities_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_activities_retry(failure: Failure, after_seconds: float = 0) -> Case[ActivitiesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_activities_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_activities_listed_default() -> Case[ActivitiesPage]:
    return Case.branch_result(LISTED, ActivitiesPage(activities=(ActivityMetadata(activity_id='3d72da26-2115-11ea-9216-fa163e6b01c0', state='completed', percent_done=100),)))

setattr(list_activities_listed_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_contact_created(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_contact_created, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_contact_uncertain(value: ContactMetadata, failure: Failure) -> Case[ContactMetadata]:
    return Case.uncertain(value, failure)

setattr(create_contact_uncertain, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_contact_already_exists(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(ALREADY_EXISTS, value, failure)

setattr(create_contact_already_exists, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_contact_provider_rejected(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_contact_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_contact_defect(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_contact_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_contact_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_contact_created_default() -> Case[ContactMetadata]:
    return Case.branch_result(CREATED, ContactMetadata(contact_id='1898ae62-4752-11e9-9c8a-fa163e6b01c1', email_address='reader@example.com', first_name='Avery', last_name='Reader', email_permission='implicit'))

setattr(create_contact_created_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_contacts_listed(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contacts_listed, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_contacts_provider_rejected(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contacts_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_contacts_invalid_response(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contacts_invalid_response, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_contacts_defect(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contacts_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_contacts_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contacts_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_contacts_listed_default() -> Case[ContactsPage]:
    return Case.branch_result(LISTED, ContactsPage(contacts=(ContactMetadata(contact_id='1898ae62-4752-11e9-9c8a-fa163e6b01c1', email_address='reader@example.com'),)))

setattr(list_contacts_listed_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_contact_updated(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_contact_updated, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_contact_not_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_contact_not_found, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_contact_provider_rejected(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_contact_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_contact_invalid_response(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_contact_invalid_response, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_contact_defect(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_contact_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_contact_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_contact_updated_default() -> Case[ContactMetadata]:
    return Case.branch_result(UPDATED, ContactMetadata(contact_id='1898ae62-4752-11e9-9c8a-fa163e6b01c1', email_address='reader@example.com', first_name='Avery', last_name='Reader', email_permission='implicit'))

setattr(update_contact_updated_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_contact_deleted(value: DeleteContactOutput, failure: Failure | None = None) -> Case[DeleteContactOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_contact_deleted, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_contact_not_found(value: DeleteContactOutput, failure: Failure | None = None) -> Case[DeleteContactOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_contact_not_found, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_contact_provider_rejected(value: DeleteContactOutput, failure: Failure | None = None) -> Case[DeleteContactOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_contact_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_contact_defect(value: DeleteContactOutput, failure: Failure | None = None) -> Case[DeleteContactOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_contact_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteContactOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_contact_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_contact_deleted_default() -> Case[DeleteContactOutput]:
    return Case.branch_result(DELETED, DeleteContactOutput(contact_id='1898ae62-4752-11e9-9c8a-fa163e6b01c1'))

setattr(delete_contact_deleted_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_contact_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_found, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_contact_not_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_not_found, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_contact_provider_rejected(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_contact_invalid_response(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_invalid_response, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_contact_defect(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_contact_found_default() -> Case[ContactMetadata]:
    return Case.branch_result(FOUND, ContactMetadata(contact_id='1898ae62-4752-11e9-9c8a-fa163e6b01c1', email_address='reader@example.com', first_name='Avery', last_name='Reader', email_permission='explicit'))

setattr(get_contact_found_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_contact_contact_missing() -> Case[ContactMetadata]:
    return Case.branch_result(NOT_FOUND, ContactMetadata(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "getContact", "Constant Contact did not find the contact."))

setattr(get_contact_contact_missing, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_contact_list_found(value: ContactListMetadata, failure: Failure | None = None) -> Case[ContactListMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_list_found, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_contact_list_not_found(value: ContactListMetadata, failure: Failure | None = None) -> Case[ContactListMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_list_not_found, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_contact_list_provider_rejected(value: ContactListMetadata, failure: Failure | None = None) -> Case[ContactListMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_list_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_contact_list_invalid_response(value: ContactListMetadata, failure: Failure | None = None) -> Case[ContactListMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_list_invalid_response, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_contact_list_defect(value: ContactListMetadata, failure: Failure | None = None) -> Case[ContactListMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_list_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_contact_list_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactListMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_list_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def get_contact_list_found_default() -> Case[ContactListMetadata]:
    return Case.branch_result(FOUND, ContactListMetadata(list_id='1898ae62-4752-11e9-9c8a-fa163e6b01c1', name='Customers'))

setattr(get_contact_list_found_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_contact_lists_listed(value: ContactListsPage, failure: Failure | None = None) -> Case[ContactListsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contact_lists_listed, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_contact_lists_provider_rejected(value: ContactListsPage, failure: Failure | None = None) -> Case[ContactListsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contact_lists_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_contact_lists_invalid_response(value: ContactListsPage, failure: Failure | None = None) -> Case[ContactListsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contact_lists_invalid_response, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_contact_lists_defect(value: ContactListsPage, failure: Failure | None = None) -> Case[ContactListsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contact_lists_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_contact_lists_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactListsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contact_lists_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def list_contact_lists_listed_default() -> Case[ContactListsPage]:
    return Case.branch_result(LISTED, ContactListsPage(lists=(ContactListMetadata(list_id='1898ae62-4752-11e9-9c8a-fa163e6b01c1', name='Customers'),)))

setattr(list_contact_lists_listed_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_contact_list_created(value: ContactListMetadata, failure: Failure | None = None) -> Case[ContactListMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_contact_list_created, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_contact_list_uncertain(value: ContactListMetadata, failure: Failure) -> Case[ContactListMetadata]:
    return Case.uncertain(value, failure)

setattr(create_contact_list_uncertain, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_contact_list_already_exists(value: ContactListMetadata, failure: Failure | None = None) -> Case[ContactListMetadata]:
    return Case.branch_result(ALREADY_EXISTS, value, failure)

setattr(create_contact_list_already_exists, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_contact_list_provider_rejected(value: ContactListMetadata, failure: Failure | None = None) -> Case[ContactListMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_contact_list_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_contact_list_defect(value: ContactListMetadata, failure: Failure | None = None) -> Case[ContactListMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_contact_list_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_contact_list_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactListMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_contact_list_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def create_contact_list_created_default() -> Case[ContactListMetadata]:
    return Case.branch_result(CREATED, ContactListMetadata(list_id='1898ae62-4752-11e9-9c8a-fa163e6b01c1', name='Customers'))

setattr(create_contact_list_created_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_contact_list_updated(value: ContactListMetadata, failure: Failure | None = None) -> Case[ContactListMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_contact_list_updated, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_contact_list_not_found(value: ContactListMetadata, failure: Failure | None = None) -> Case[ContactListMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_contact_list_not_found, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_contact_list_provider_rejected(value: ContactListMetadata, failure: Failure | None = None) -> Case[ContactListMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_contact_list_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_contact_list_defect(value: ContactListMetadata, failure: Failure | None = None) -> Case[ContactListMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_contact_list_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_contact_list_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactListMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_contact_list_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def update_contact_list_updated_default() -> Case[ContactListMetadata]:
    return Case.branch_result(UPDATED, ContactListMetadata(list_id='1898ae62-4752-11e9-9c8a-fa163e6b01c1', name='Preferred Customers'))

setattr(update_contact_list_updated_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_contact_list_accepted(value: DeleteContactListOutput, failure: Failure | None = None) -> Case[DeleteContactListOutput]:
    return Case.branch_result(ACCEPTED, value, failure)

setattr(delete_contact_list_accepted, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_contact_list_not_found(value: DeleteContactListOutput, failure: Failure | None = None) -> Case[DeleteContactListOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_contact_list_not_found, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_contact_list_provider_rejected(value: DeleteContactListOutput, failure: Failure | None = None) -> Case[DeleteContactListOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_contact_list_provider_rejected, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_contact_list_defect(value: DeleteContactListOutput, failure: Failure | None = None) -> Case[DeleteContactListOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_contact_list_defect, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_contact_list_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteContactListOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_contact_list_retry, '__module__', "dex_connectors.constantcontact.constantcontactmock")

def delete_contact_list_accepted_default() -> Case[DeleteContactListOutput]:
    return Case.branch_result(ACCEPTED, DeleteContactListOutput(list_id='1898ae62-4752-11e9-9c8a-fa163e6b01c1'))

setattr(delete_contact_list_accepted_default, '__module__', "dex_connectors.constantcontact.constantcontactmock")


class Mock:

    def __init__(self, connection_name: str = "constantcontact") -> None:
        self.get_segment_script: Query[GetSegmentInput, SegmentMetadata] = Query(GET_SEGMENT_DEFINITION)
        self.get_segment_script.default(get_segment_found_default())
        self.list_segments_script: Query[ListSegmentsInput, SegmentsPage] = Query(LIST_SEGMENTS_DEFINITION)
        self.list_segments_script.default(list_segments_listed_default())
        self.create_segment_script: Mutation[CreateSegmentInput, SegmentMetadata] = Mutation(CREATE_SEGMENT_DEFINITION)
        self.create_segment_script.default(create_segment_created_default())
        self.update_segment_script: Mutation[UpdateSegmentInput, SegmentMetadata] = Mutation(UPDATE_SEGMENT_DEFINITION)
        self.update_segment_script.default(update_segment_updated_default())
        self.delete_segment_script: Mutation[DeleteSegmentInput, DeleteSegmentOutput] = Mutation(DELETE_SEGMENT_DEFINITION)
        self.delete_segment_script.default(delete_segment_deleted_default())
        self.get_activity_script: Query[GetActivityInput, ActivityMetadata] = Query(GET_ACTIVITY_DEFINITION)
        self.get_activity_script.default(get_activity_found_default())
        self.list_activities_script: Query[ListActivitiesInput, ActivitiesPage] = Query(LIST_ACTIVITIES_DEFINITION)
        self.list_activities_script.default(list_activities_listed_default())
        self.create_contact_script: Mutation[CreateContactInput, ContactMetadata] = Mutation(CREATE_CONTACT_DEFINITION)
        self.create_contact_script.default(create_contact_created_default())
        self.list_contacts_script: Query[ListContactsInput, ContactsPage] = Query(LIST_CONTACTS_DEFINITION)
        self.list_contacts_script.default(list_contacts_listed_default())
        self.update_contact_script: Mutation[UpdateContactInput, ContactMetadata] = Mutation(UPDATE_CONTACT_DEFINITION)
        self.update_contact_script.default(update_contact_updated_default())
        self.delete_contact_script: Mutation[DeleteContactInput, DeleteContactOutput] = Mutation(DELETE_CONTACT_DEFINITION)
        self.delete_contact_script.default(delete_contact_deleted_default())
        self.get_contact_script: Query[GetContactInput, ContactMetadata] = Query(GET_CONTACT_DEFINITION)
        self.get_contact_script.default(get_contact_found_default())
        self.get_contact_list_script: Query[GetContactListInput, ContactListMetadata] = Query(GET_CONTACT_LIST_DEFINITION)
        self.get_contact_list_script.default(get_contact_list_found_default())
        self.list_contact_lists_script: Query[ListContactListsInput, ContactListsPage] = Query(LIST_CONTACT_LISTS_DEFINITION)
        self.list_contact_lists_script.default(list_contact_lists_listed_default())
        self.create_contact_list_script: Mutation[CreateContactListInput, ContactListMetadata] = Mutation(CREATE_CONTACT_LIST_DEFINITION)
        self.create_contact_list_script.default(create_contact_list_created_default())
        self.update_contact_list_script: Mutation[UpdateContactListInput, ContactListMetadata] = Mutation(UPDATE_CONTACT_LIST_DEFINITION)
        self.update_contact_list_script.default(update_contact_list_updated_default())
        self.delete_contact_list_script: Mutation[DeleteContactListInput, DeleteContactListOutput] = Mutation(DELETE_CONTACT_LIST_DEFINITION)
        self.delete_contact_list_script.default(delete_contact_list_accepted_default())
        self._connection = new_connection_with_operations(
            get_segment=self.get_segment_script,
            list_segments=self.list_segments_script,
            create_segment=self.create_segment_script,
            update_segment=self.update_segment_script,
            delete_segment=self.delete_segment_script,
            get_activity=self.get_activity_script,
            list_activities=self.list_activities_script,
            create_contact=self.create_contact_script,
            list_contacts=self.list_contacts_script,
            update_contact=self.update_contact_script,
            delete_contact=self.delete_contact_script,
            get_contact=self.get_contact_script,
            get_contact_list=self.get_contact_list_script,
            list_contact_lists=self.list_contact_lists_script,
            create_contact_list=self.create_contact_list_script,
            update_contact_list=self.update_contact_list_script,
            delete_contact_list=self.delete_contact_list_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.constantcontact.constantcontactmock")

__all__ = [
    "Mock",
    "get_segment_found",
    "get_segment_not_found",
    "get_segment_provider_rejected",
    "get_segment_invalid_response",
    "get_segment_defect",
    "get_segment_retry",
    "get_segment_found_default",
    "list_segments_listed",
    "list_segments_provider_rejected",
    "list_segments_invalid_response",
    "list_segments_defect",
    "list_segments_retry",
    "list_segments_listed_default",
    "create_segment_created",
    "create_segment_uncertain",
    "create_segment_already_exists",
    "create_segment_provider_rejected",
    "create_segment_defect",
    "create_segment_retry",
    "create_segment_created_default",
    "update_segment_updated",
    "update_segment_not_found",
    "update_segment_provider_rejected",
    "update_segment_invalid_response",
    "update_segment_defect",
    "update_segment_retry",
    "update_segment_updated_default",
    "delete_segment_deleted",
    "delete_segment_not_found",
    "delete_segment_provider_rejected",
    "delete_segment_defect",
    "delete_segment_retry",
    "delete_segment_deleted_default",
    "get_activity_found",
    "get_activity_not_found",
    "get_activity_provider_rejected",
    "get_activity_invalid_response",
    "get_activity_defect",
    "get_activity_retry",
    "get_activity_found_default",
    "list_activities_listed",
    "list_activities_provider_rejected",
    "list_activities_invalid_response",
    "list_activities_defect",
    "list_activities_retry",
    "list_activities_listed_default",
    "create_contact_created",
    "create_contact_uncertain",
    "create_contact_already_exists",
    "create_contact_provider_rejected",
    "create_contact_defect",
    "create_contact_retry",
    "create_contact_created_default",
    "list_contacts_listed",
    "list_contacts_provider_rejected",
    "list_contacts_invalid_response",
    "list_contacts_defect",
    "list_contacts_retry",
    "list_contacts_listed_default",
    "update_contact_updated",
    "update_contact_not_found",
    "update_contact_provider_rejected",
    "update_contact_invalid_response",
    "update_contact_defect",
    "update_contact_retry",
    "update_contact_updated_default",
    "delete_contact_deleted",
    "delete_contact_not_found",
    "delete_contact_provider_rejected",
    "delete_contact_defect",
    "delete_contact_retry",
    "delete_contact_deleted_default",
    "get_contact_found",
    "get_contact_not_found",
    "get_contact_provider_rejected",
    "get_contact_invalid_response",
    "get_contact_defect",
    "get_contact_retry",
    "get_contact_found_default",
    "get_contact_contact_missing",
    "get_contact_list_found",
    "get_contact_list_not_found",
    "get_contact_list_provider_rejected",
    "get_contact_list_invalid_response",
    "get_contact_list_defect",
    "get_contact_list_retry",
    "get_contact_list_found_default",
    "list_contact_lists_listed",
    "list_contact_lists_provider_rejected",
    "list_contact_lists_invalid_response",
    "list_contact_lists_defect",
    "list_contact_lists_retry",
    "list_contact_lists_listed_default",
    "create_contact_list_created",
    "create_contact_list_uncertain",
    "create_contact_list_already_exists",
    "create_contact_list_provider_rejected",
    "create_contact_list_defect",
    "create_contact_list_retry",
    "create_contact_list_created_default",
    "update_contact_list_updated",
    "update_contact_list_not_found",
    "update_contact_list_provider_rejected",
    "update_contact_list_defect",
    "update_contact_list_retry",
    "update_contact_list_updated_default",
    "delete_contact_list_accepted",
    "delete_contact_list_not_found",
    "delete_contact_list_provider_rejected",
    "delete_contact_list_defect",
    "delete_contact_list_retry",
    "delete_contact_list_accepted_default",
]
