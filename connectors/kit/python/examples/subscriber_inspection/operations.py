# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Kit subscriber, tag, form, custom field, and sequence Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.kit import (
    AddSubscriberToFormInput,
    AddSubscriberToSequenceInput,
    Connection,
    CreateCustomFieldInput,
    CreateTagInput,
    CustomFieldDeletion,
    CustomFieldIDInput,
    CustomFieldMetadata,
    CustomFieldsPage,
    FormsPage,
    GetSubscriberInput,
    ListCustomFieldsInput,
    ListFormsInput,
    ListFormSubscribersInput,
    ListSequencesInput,
    ListSequenceSubscribersInput,
    ListTagsInput,
    ListTagSubscribersInput,
    SequencesPage,
    SubscriberMetadata,
    SubscribersPage,
    TagMetadata,
    TagRemoval,
    TagsPage,
    TagSubscriberInput,
    UpdateCustomFieldInput,
    UpsertSubscriberInput,
    new_add_subscriber_to_form_step,
    new_add_subscriber_to_sequence_step,
    new_create_custom_field_step,
    new_create_tag_step,
    new_delete_custom_field_step,
    new_get_subscriber_step,
    new_list_custom_fields_step,
    new_list_form_subscribers_step,
    new_list_forms_step,
    new_list_sequence_subscribers_step,
    new_list_sequences_step,
    new_list_tag_subscribers_step,
    new_list_tags_step,
    new_remove_tag_from_subscriber_step,
    new_tag_subscriber_step,
    new_update_custom_field_step,
    new_upsert_subscriber_step,
)

CONNECTION_NAME = "kit"


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the found result."
class _GetSubscriberCompleted(dex.Step[QueryResult[SubscriberMetadata]]):
    def get_step_type(self) -> str:
        return "KitGetSubscriberCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubscriberMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSubscriberFlow(dex.Flow[GetSubscriberInput]):
    """Read one subscriber's metadata."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetSubscriberCompleted()
        self._operation = new_get_subscriber_step(
            step_type="KitGetSubscriber",
            step_input_type=GetSubscriberInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "Read one subscriber's metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitGetSubscriberPython"

    def get_steps(self) -> dex.StepList[GetSubscriberInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the upserted result."
class _UpsertSubscriberCompleted(dex.Step[MutationResult[SubscriberMetadata]]):
    def get_step_type(self) -> str:
        return "KitUpsertSubscriberCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriberMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpsertSubscriberFlow(dex.Flow[UpsertSubscriberInput]):
    """Create or update a subscriber by email address."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpsertSubscriberCompleted()
        self._operation = new_upsert_subscriber_step(
            step_type="KitUpsertSubscriber",
            step_input_type=UpsertSubscriberInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "Create or update a subscriber by email address.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            upserted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitUpsertSubscriberPython"

    def get_steps(self) -> dex.StepList[UpsertSubscriberInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the listed result."
class _ListTagsCompleted(dex.Step[QueryResult[TagsPage]]):
    def get_step_type(self) -> str:
        return "KitListTagsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TagsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTagsFlow(dex.Flow[ListTagsInput]):
    """List one cursor page of tag IDs and names."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTagsCompleted()
        self._operation = new_list_tags_step(
            step_type="KitListTags",
            step_input_type=ListTagsInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "List one cursor page of tag IDs and names.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitListTagsPython"

    def get_steps(self) -> dex.StepList[ListTagsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the created result."
class _CreateTagCompleted(dex.Step[MutationResult[TagMetadata]]):
    def get_step_type(self) -> str:
        return "KitCreateTagCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TagMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateTagFlow(dex.Flow[CreateTagInput]):
    """Create a tag, reusing a case-insensitive name match."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateTagCompleted()
        self._operation = new_create_tag_step(
            step_type="KitCreateTag",
            step_input_type=CreateTagInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "Create a tag, reusing a case-insensitive name match.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitCreateTagPython"

    def get_steps(self) -> dex.StepList[CreateTagInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the tagged result."
class _TagSubscriberCompleted(dex.Step[MutationResult[SubscriberMetadata]]):
    def get_step_type(self) -> str:
        return "KitTagSubscriberCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriberMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class TagSubscriberFlow(dex.Flow[TagSubscriberInput]):
    """Attach an existing tag to an existing subscriber."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _TagSubscriberCompleted()
        self._operation = new_tag_subscriber_step(
            step_type="KitTagSubscriber",
            step_input_type=TagSubscriberInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "Attach an existing tag to an existing subscriber.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            tagged=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitTagSubscriberPython"

    def get_steps(self) -> dex.StepList[TagSubscriberInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the removed result."
class _RemoveTagFromSubscriberCompleted(dex.Step[MutationResult[TagRemoval]]):
    def get_step_type(self) -> str:
        return "KitRemoveTagFromSubscriberCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TagRemoval]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RemoveTagFromSubscriberFlow(dex.Flow[TagSubscriberInput]):
    """Remove one tag from a subscriber."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RemoveTagFromSubscriberCompleted()
        self._operation = new_remove_tag_from_subscriber_step(
            step_type="KitRemoveTagFromSubscriber",
            step_input_type=TagSubscriberInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "Remove one tag from a subscriber.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            removed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitRemoveTagFromSubscriberPython"

    def get_steps(self) -> dex.StepList[TagSubscriberInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the listed result."
class _ListCustomFieldsCompleted(dex.Step[QueryResult[CustomFieldsPage]]):
    def get_step_type(self) -> str:
        return "KitListCustomFieldsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CustomFieldsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCustomFieldsFlow(dex.Flow[ListCustomFieldsInput]):
    """List one cursor page of subscriber custom fields."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCustomFieldsCompleted()
        self._operation = new_list_custom_fields_step(
            step_type="KitListCustomFields",
            step_input_type=ListCustomFieldsInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "List one cursor page of subscriber custom fields.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitListCustomFieldsPython"

    def get_steps(self) -> dex.StepList[ListCustomFieldsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the created result."
class _CreateCustomFieldCompleted(dex.Step[MutationResult[CustomFieldMetadata]]):
    def get_step_type(self) -> str:
        return "KitCreateCustomFieldCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CustomFieldMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCustomFieldFlow(dex.Flow[CreateCustomFieldInput]):
    """Create or reuse a custom field by unique label."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCustomFieldCompleted()
        self._operation = new_create_custom_field_step(
            step_type="KitCreateCustomField",
            step_input_type=CreateCustomFieldInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "Create or reuse a custom field by unique label.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitCreateCustomFieldPython"

    def get_steps(self) -> dex.StepList[CreateCustomFieldInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the updated result."
class _UpdateCustomFieldCompleted(dex.Step[MutationResult[CustomFieldMetadata]]):
    def get_step_type(self) -> str:
        return "KitUpdateCustomFieldCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CustomFieldMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCustomFieldFlow(dex.Flow[UpdateCustomFieldInput]):
    """Replace a custom field's label."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCustomFieldCompleted()
        self._operation = new_update_custom_field_step(
            step_type="KitUpdateCustomField",
            step_input_type=UpdateCustomFieldInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "Replace a custom field's label.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitUpdateCustomFieldPython"

    def get_steps(self) -> dex.StepList[UpdateCustomFieldInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the deleted result."
class _DeleteCustomFieldCompleted(dex.Step[MutationResult[CustomFieldDeletion]]):
    def get_step_type(self) -> str:
        return "KitDeleteCustomFieldCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CustomFieldDeletion]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteCustomFieldFlow(dex.Flow[CustomFieldIDInput]):
    """Delete a custom field and its subscriber values."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteCustomFieldCompleted()
        self._operation = new_delete_custom_field_step(
            step_type="KitDeleteCustomField",
            step_input_type=CustomFieldIDInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "Delete a custom field and its subscriber values.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitDeleteCustomFieldPython"

    def get_steps(self) -> dex.StepList[CustomFieldIDInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the listed result."
class _ListFormsCompleted(dex.Step[QueryResult[FormsPage]]):
    def get_step_type(self) -> str:
        return "KitListFormsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[FormsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListFormsFlow(dex.Flow[ListFormsInput]):
    """List one cursor page of Kit forms and landing pages."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListFormsCompleted()
        self._operation = new_list_forms_step(
            step_type="KitListForms",
            step_input_type=ListFormsInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "List one cursor page of Kit forms and landing pages.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitListFormsPython"

    def get_steps(self) -> dex.StepList[ListFormsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the listed result."
class _ListFormSubscribersCompleted(dex.Step[QueryResult[SubscribersPage]]):
    def get_step_type(self) -> str:
        return "KitListFormSubscribersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubscribersPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListFormSubscribersFlow(dex.Flow[ListFormSubscribersInput]):
    """List one cursor page of a form's subscribers."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListFormSubscribersCompleted()
        self._operation = new_list_form_subscribers_step(
            step_type="KitListFormSubscribers",
            step_input_type=ListFormSubscribersInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "List one cursor page of a form's subscribers.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitListFormSubscribersPython"

    def get_steps(self) -> dex.StepList[ListFormSubscribersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the added result."
class _AddSubscriberToFormCompleted(dex.Step[MutationResult[SubscriberMetadata]]):
    def get_step_type(self) -> str:
        return "KitAddSubscriberToFormCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriberMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AddSubscriberToFormFlow(dex.Flow[AddSubscriberToFormInput]):
    """Add an existing subscriber to a form with a referrer URL."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _AddSubscriberToFormCompleted()
        self._operation = new_add_subscriber_to_form_step(
            step_type="KitAddSubscriberToForm",
            step_input_type=AddSubscriberToFormInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "Add an existing subscriber to a form with a referrer URL.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            added=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitAddSubscriberToFormPython"

    def get_steps(self) -> dex.StepList[AddSubscriberToFormInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the listed result."
class _ListSequencesCompleted(dex.Step[QueryResult[SequencesPage]]):
    def get_step_type(self) -> str:
        return "KitListSequencesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SequencesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSequencesFlow(dex.Flow[ListSequencesInput]):
    """List one cursor page of Kit email sequences."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSequencesCompleted()
        self._operation = new_list_sequences_step(
            step_type="KitListSequences",
            step_input_type=ListSequencesInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "List one cursor page of Kit email sequences.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitListSequencesPython"

    def get_steps(self) -> dex.StepList[ListSequencesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the listed result."
class _ListSequenceSubscribersCompleted(dex.Step[QueryResult[SubscribersPage]]):
    def get_step_type(self) -> str:
        return "KitListSequenceSubscribersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubscribersPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSequenceSubscribersFlow(dex.Flow[ListSequenceSubscribersInput]):
    """List one cursor page of a sequence's subscribers."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSequenceSubscribersCompleted()
        self._operation = new_list_sequence_subscribers_step(
            step_type="KitListSequenceSubscribers",
            step_input_type=ListSequenceSubscribersInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "List one cursor page of a sequence's subscribers.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitListSequenceSubscribersPython"

    def get_steps(self) -> dex.StepList[ListSequenceSubscribersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the added result."
class _AddSubscriberToSequenceCompleted(dex.Step[MutationResult[SubscriberMetadata]]):
    def get_step_type(self) -> str:
        return "KitAddSubscriberToSequenceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriberMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AddSubscriberToSequenceFlow(dex.Flow[AddSubscriberToSequenceInput]):
    """Add an existing subscriber to a sequence with bounded sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _AddSubscriberToSequenceCompleted()
        self._operation = new_add_subscriber_to_sequence_step(
            step_type="KitAddSubscriberToSequence",
            step_input_type=AddSubscriberToSequenceInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "Add an existing subscriber to a sequence with bounded sends.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            added=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitAddSubscriberToSequencePython"

    def get_steps(self) -> dex.StepList[AddSubscriberToSequenceInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:kit group-label:"Kit"
# dex:explanation text:"Return the listed result."
class _ListTagSubscribersCompleted(dex.Step[QueryResult[SubscribersPage]]):
    def get_step_type(self) -> str:
        return "KitListTagSubscribersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubscribersPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTagSubscribersFlow(dex.Flow[ListTagSubscribersInput]):
    """List one cursor page of subscribers who have a tag."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTagSubscribersCompleted()
        self._operation = new_list_tag_subscribers_step(
            step_type="KitListTagSubscribers",
            step_input_type=ListTagSubscribersInput,
            annotations={
                "groupId": "kit",
                "groupLabel": "Kit",
                "explanation": "List one cursor page of subscribers who have a tag.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "KitListTagSubscribersPython"

    def get_steps(self) -> dex.StepList[ListTagSubscribersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
