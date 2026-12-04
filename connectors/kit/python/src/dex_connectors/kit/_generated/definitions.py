# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "kit"
PROVIDER = "kit"
LIST_SUBSCRIBERS_OPERATION_ID = "listSubscribers"
GET_SUBSCRIBER_OPERATION_ID = "getSubscriber"
UPSERT_SUBSCRIBER_OPERATION_ID = "upsertSubscriber"
LIST_TAGS_OPERATION_ID = "listTags"
CREATE_TAG_OPERATION_ID = "createTag"
TAG_SUBSCRIBER_OPERATION_ID = "tagSubscriber"
REMOVE_TAG_FROM_SUBSCRIBER_OPERATION_ID = "removeTagFromSubscriber"
LIST_CUSTOM_FIELDS_OPERATION_ID = "listCustomFields"
CREATE_CUSTOM_FIELD_OPERATION_ID = "createCustomField"
UPDATE_CUSTOM_FIELD_OPERATION_ID = "updateCustomField"
DELETE_CUSTOM_FIELD_OPERATION_ID = "deleteCustomField"
LIST_FORMS_OPERATION_ID = "listForms"
LIST_FORM_SUBSCRIBERS_OPERATION_ID = "listFormSubscribers"
ADD_SUBSCRIBER_TO_FORM_OPERATION_ID = "addSubscriberToForm"
LIST_SEQUENCES_OPERATION_ID = "listSequences"
LIST_SEQUENCE_SUBSCRIBERS_OPERATION_ID = "listSequenceSubscribers"
ADD_SUBSCRIBER_TO_SEQUENCE_OPERATION_ID = "addSubscriberToSequence"
LIST_TAG_SUBSCRIBERS_OPERATION_ID = "listTagSubscribers"
ADDED = "added"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
REMOVED = "removed"
TAGGED = "tagged"
UNCERTAIN = "uncertain"
UPDATED = "updated"
UPSERTED = "upserted"

LIST_SUBSCRIBERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SUBSCRIBERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Kit returned the selected subscriber page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Kit conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Kit returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SUBSCRIBER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SUBSCRIBER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Kit returned subscriber metadata.", False),
        BranchDefinition(NOT_FOUND, "No subscriber with this ID is visible to the API user.", True),
        BranchDefinition(PROVIDER_REJECTED, "Kit conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Kit returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPSERT_SUBSCRIBER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPSERT_SUBSCRIBER_OPERATION_ID),
    (
        BranchDefinition(UPSERTED, "Kit returned the created or updated subscriber.", False),
        BranchDefinition(PROVIDER_REJECTED, "Kit conclusively rejected the subscriber.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_TAGS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TAGS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Kit returned a tag page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Kit conclusively rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Kit returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_TAG_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TAG_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Kit returned the created or matching tag.", False),
        BranchDefinition(PROVIDER_REJECTED, "Kit conclusively rejected the tag.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

TAG_SUBSCRIBER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TAG_SUBSCRIBER_OPERATION_ID),
    (
        BranchDefinition(TAGGED, "Kit returned the tagged subscriber.", False),
        BranchDefinition(NOT_FOUND, "The tag or subscriber does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Kit conclusively rejected the tag application.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REMOVE_TAG_FROM_SUBSCRIBER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REMOVE_TAG_FROM_SUBSCRIBER_OPERATION_ID),
    (
        BranchDefinition(REMOVED, "Kit removed the tag association.", False),
        BranchDefinition(NOT_FOUND, "The tag or subscriber does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Kit conclusively rejected the tag removal.", True),
        BranchDefinition(INVALID_RESPONSE, "Kit returned an oversized response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_CUSTOM_FIELDS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CUSTOM_FIELDS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Kit returned a custom-field page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Kit rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Kit returned invalid custom-field JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_CUSTOM_FIELD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CUSTOM_FIELD_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Kit created or reused the field.", False),
        BranchDefinition(PROVIDER_REJECTED, "Kit rejected the label.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_CUSTOM_FIELD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CUSTOM_FIELD_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Kit updated the field label.", False),
        BranchDefinition(NOT_FOUND, "Kit did not find the field.", True),
        BranchDefinition(PROVIDER_REJECTED, "Kit rejected the label.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CUSTOM_FIELD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CUSTOM_FIELD_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Kit deleted the field.", False),
        BranchDefinition(NOT_FOUND, "Kit did not find the field.", True),
        BranchDefinition(PROVIDER_REJECTED, "Kit rejected deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Kit returned unexpected deletion data.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_FORMS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_FORMS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Kit returned a form page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Kit rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Kit returned invalid form JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_FORM_SUBSCRIBERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_FORM_SUBSCRIBERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Kit returned a subscriber page.", False),
        BranchDefinition(NOT_FOUND, "Kit did not find the form.", True),
        BranchDefinition(PROVIDER_REJECTED, "Kit rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Kit returned invalid subscriber JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

ADD_SUBSCRIBER_TO_FORM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ADD_SUBSCRIBER_TO_FORM_OPERATION_ID),
    (
        BranchDefinition(ADDED, "Kit added or found the form subscription.", False),
        BranchDefinition(NOT_FOUND, "Kit did not find the form or subscriber.", True),
        BranchDefinition(PROVIDER_REJECTED, "Kit rejected the form subscription.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_SEQUENCES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SEQUENCES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Kit returned a sequence page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Kit rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Kit returned invalid sequence JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SEQUENCE_SUBSCRIBERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SEQUENCE_SUBSCRIBERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Kit returned a subscriber page.", False),
        BranchDefinition(NOT_FOUND, "Kit did not find the sequence.", True),
        BranchDefinition(PROVIDER_REJECTED, "Kit rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Kit returned invalid subscriber JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

ADD_SUBSCRIBER_TO_SEQUENCE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ADD_SUBSCRIBER_TO_SEQUENCE_OPERATION_ID),
    (
        BranchDefinition(ADDED, "Kit added or found the sequence membership.", False),
        BranchDefinition(NOT_FOUND, "Kit did not find the sequence or subscriber.", True),
        BranchDefinition(PROVIDER_REJECTED, "Kit rejected the sequence membership.", True),
        BranchDefinition(UNCERTAIN, "The sequence-add outcome cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

LIST_TAG_SUBSCRIBERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TAG_SUBSCRIBERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Kit returned a subscriber page.", False),
        BranchDefinition(NOT_FOUND, "Kit did not find the tag.", True),
        BranchDefinition(PROVIDER_REJECTED, "Kit rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Kit returned invalid subscriber JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
