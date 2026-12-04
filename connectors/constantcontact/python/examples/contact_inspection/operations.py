# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Constant Contact management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.constantcontact import (
    ActivitiesPage,
    ActivityMetadata,
    Connection,
    ContactListMetadata,
    ContactListsPage,
    ContactMetadata,
    ContactsPage,
    CreateContactInput,
    CreateContactListInput,
    CreateSegmentInput,
    DeleteContactInput,
    DeleteContactListInput,
    DeleteContactListOutput,
    DeleteContactOutput,
    DeleteSegmentInput,
    DeleteSegmentOutput,
    GetActivityInput,
    GetContactListInput,
    GetSegmentInput,
    ListActivitiesInput,
    ListContactListsInput,
    ListContactsInput,
    ListSegmentsInput,
    SegmentMetadata,
    SegmentsPage,
    UpdateContactInput,
    UpdateContactListInput,
    UpdateSegmentInput,
    new_create_contact_list_step,
    new_create_contact_step,
    new_create_segment_step,
    new_delete_contact_list_step,
    new_delete_contact_step,
    new_delete_segment_step,
    new_get_activity_step,
    new_get_contact_list_step,
    new_get_segment_step,
    new_list_activities_step,
    new_list_contact_lists_step,
    new_list_contacts_step,
    new_list_segments_step,
    new_update_contact_list_step,
    new_update_contact_step,
    new_update_segment_step,
)

CONNECTION_NAME = "constantcontact"


# dex:group group-id:constantcontact group-label:"Constant Contact"
# dex:explanation text:"Return the found result."
class _GetSegmentCompleted(dex.Step[QueryResult[SegmentMetadata]]):
    def get_step_type(self) -> str:
        return "ConstantContactGetSegmentCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SegmentMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSegmentFlow(dex.Flow[GetSegmentInput]):
    """Read a segment and its complete selection criteria."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetSegmentCompleted()
        self._operation = new_get_segment_step(
            step_type="ConstantContactGetSegment",
            step_input_type=GetSegmentInput,
            annotations={
                "groupId": "constantcontact",
                "groupLabel": "Constant Contact",
                "explanation": "Read a segment and its complete selection criteria.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ConstantContactGetSegmentPython"

    def get_steps(self) -> dex.StepList[GetSegmentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:constantcontact group-label:"Constant Contact"
# dex:explanation text:"Return the listed result."
class _ListSegmentsCompleted(dex.Step[QueryResult[SegmentsPage]]):
    def get_step_type(self) -> str:
        return "ConstantContactListSegmentsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SegmentsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSegmentsFlow(dex.Flow[ListSegmentsInput]):
    """Read a bounded page of segments."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSegmentsCompleted()
        self._operation = new_list_segments_step(
            step_type="ConstantContactListSegments",
            step_input_type=ListSegmentsInput,
            annotations={
                "groupId": "constantcontact",
                "groupLabel": "Constant Contact",
                "explanation": "Read a bounded page of segments.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ConstantContactListSegmentsPython"

    def get_steps(self) -> dex.StepList[ListSegmentsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:constantcontact group-label:"Constant Contact"
# dex:explanation text:"Return the created result."
class _CreateSegmentCompleted(dex.Step[MutationResult[SegmentMetadata]]):
    def get_step_type(self) -> str:
        return "ConstantContactCreateSegmentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SegmentMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateSegmentFlow(dex.Flow[CreateSegmentInput]):
    """Create a uniquely named segment with complete selection criteria."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateSegmentCompleted()
        self._operation = new_create_segment_step(
            step_type="ConstantContactCreateSegment",
            step_input_type=CreateSegmentInput,
            annotations={
                "groupId": "constantcontact",
                "groupLabel": "Constant Contact",
                "explanation": "Create a uniquely named segment with complete selection criteria.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ConstantContactCreateSegmentPython"

    def get_steps(self) -> dex.StepList[CreateSegmentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:constantcontact group-label:"Constant Contact"
# dex:explanation text:"Return the updated result."
class _UpdateSegmentCompleted(dex.Step[MutationResult[SegmentMetadata]]):
    def get_step_type(self) -> str:
        return "ConstantContactUpdateSegmentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SegmentMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateSegmentFlow(dex.Flow[UpdateSegmentInput]):
    """Replace the name of one segment and complete criteria."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateSegmentCompleted()
        self._operation = new_update_segment_step(
            step_type="ConstantContactUpdateSegment",
            step_input_type=UpdateSegmentInput,
            annotations={
                "groupId": "constantcontact",
                "groupLabel": "Constant Contact",
                "explanation": "Replace the name of one segment and complete criteria.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ConstantContactUpdateSegmentPython"

    def get_steps(self) -> dex.StepList[UpdateSegmentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:constantcontact group-label:"Constant Contact"
# dex:explanation text:"Return the deleted result."
class _DeleteSegmentCompleted(dex.Step[MutationResult[DeleteSegmentOutput]]):
    def get_step_type(self) -> str:
        return "ConstantContactDeleteSegmentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteSegmentOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteSegmentFlow(dex.Flow[DeleteSegmentInput]):
    """Remove one segment from the active collection."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteSegmentCompleted()
        self._operation = new_delete_segment_step(
            step_type="ConstantContactDeleteSegment",
            step_input_type=DeleteSegmentInput,
            annotations={
                "groupId": "constantcontact",
                "groupLabel": "Constant Contact",
                "explanation": "Remove one segment from the active collection.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ConstantContactDeleteSegmentPython"

    def get_steps(self) -> dex.StepList[DeleteSegmentInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:constantcontact group-label:"Constant Contact"
# dex:explanation text:"Return the found result."
class _GetActivityCompleted(dex.Step[QueryResult[ActivityMetadata]]):
    def get_step_type(self) -> str:
        return "ConstantContactGetActivityCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ActivityMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetActivityFlow(dex.Flow[GetActivityInput]):
    """Read the current state and progress of one recent bulk activity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetActivityCompleted()
        self._operation = new_get_activity_step(
            step_type="ConstantContactGetActivity",
            step_input_type=GetActivityInput,
            annotations={
                "groupId": "constantcontact",
                "groupLabel": "Constant Contact",
                "explanation": "Read the current state and progress of one recent bulk activity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ConstantContactGetActivityPython"

    def get_steps(self) -> dex.StepList[GetActivityInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:constantcontact group-label:"Constant Contact"
# dex:explanation text:"Return the listed result."
class _ListActivitiesCompleted(dex.Step[QueryResult[ActivitiesPage]]):
    def get_step_type(self) -> str:
        return "ConstantContactListActivitiesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ActivitiesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListActivitiesFlow(dex.Flow[ListActivitiesInput]):
    """Read recent bulk activity states retained for ten days."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListActivitiesCompleted()
        self._operation = new_list_activities_step(
            step_type="ConstantContactListActivities",
            step_input_type=ListActivitiesInput,
            annotations={
                "groupId": "constantcontact",
                "groupLabel": "Constant Contact",
                "explanation": "Read recent bulk activity states retained for ten days.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ConstantContactListActivitiesPython"

    def get_steps(self) -> dex.StepList[ListActivitiesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:constantcontact group-label:"Constant Contact"
# dex:explanation text:"Return the created result."
class _CreateContactCompleted(dex.Step[MutationResult[ContactMetadata]]):
    def get_step_type(self) -> str:
        return "ConstantContactCreateContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateContactFlow(dex.Flow[CreateContactInput]):
    """Create an email contact with its documented permission and source."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateContactCompleted()
        self._operation = new_create_contact_step(
            step_type="ConstantContactCreateContact",
            step_input_type=CreateContactInput,
            annotations={
                "groupId": "constantcontact",
                "groupLabel": "Constant Contact",
                "explanation": "Create an email contact with its documented permission and source.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ConstantContactCreateContactPython"

    def get_steps(self) -> dex.StepList[CreateContactInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:constantcontact group-label:"Constant Contact"
# dex:explanation text:"Return the listed result."
class _ListContactsCompleted(dex.Step[QueryResult[ContactsPage]]):
    def get_step_type(self) -> str:
        return "ConstantContactListContactsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContactsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContactsFlow(dex.Flow[ListContactsInput]):
    """Search contacts by exact email or page through the contact collection."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListContactsCompleted()
        self._operation = new_list_contacts_step(
            step_type="ConstantContactListContacts",
            step_input_type=ListContactsInput,
            annotations={
                "groupId": "constantcontact",
                "groupLabel": "Constant Contact",
                "explanation": "Search contacts by exact email or page through the contact collection.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ConstantContactListContactsPython"

    def get_steps(self) -> dex.StepList[ListContactsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:constantcontact group-label:"Constant Contact"
# dex:explanation text:"Return the updated result."
class _UpdateContactCompleted(dex.Step[MutationResult[ContactMetadata]]):
    def get_step_type(self) -> str:
        return "ConstantContactUpdateContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateContactFlow(dex.Flow[UpdateContactInput]):
    """Update selected fields while preserving the other contact core fields."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateContactCompleted()
        self._operation = new_update_contact_step(
            step_type="ConstantContactUpdateContact",
            step_input_type=UpdateContactInput,
            annotations={
                "groupId": "constantcontact",
                "groupLabel": "Constant Contact",
                "explanation": "Update selected fields while preserving the other contact core fields.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ConstantContactUpdateContactPython"

    def get_steps(self) -> dex.StepList[UpdateContactInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:constantcontact group-label:"Constant Contact"
# dex:explanation text:"Return the deleted result."
class _DeleteContactCompleted(dex.Step[MutationResult[DeleteContactOutput]]):
    def get_step_type(self) -> str:
        return "ConstantContactDeleteContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteContactOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteContactFlow(dex.Flow[DeleteContactInput]):
    """Delete one contact and its list memberships by contact UUID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteContactCompleted()
        self._operation = new_delete_contact_step(
            step_type="ConstantContactDeleteContact",
            step_input_type=DeleteContactInput,
            annotations={
                "groupId": "constantcontact",
                "groupLabel": "Constant Contact",
                "explanation": "Delete one contact and its list memberships by contact UUID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ConstantContactDeleteContactPython"

    def get_steps(self) -> dex.StepList[DeleteContactInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:constantcontact group-label:"Constant Contact"
# dex:explanation text:"Return the found result."
class _GetContactListCompleted(dex.Step[QueryResult[ContactListMetadata]]):
    def get_step_type(self) -> str:
        return "ConstantContactGetContactListCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContactListMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetContactListFlow(dex.Flow[GetContactListInput]):
    """Read one contact list by UUID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetContactListCompleted()
        self._operation = new_get_contact_list_step(
            step_type="ConstantContactGetContactList",
            step_input_type=GetContactListInput,
            annotations={
                "groupId": "constantcontact",
                "groupLabel": "Constant Contact",
                "explanation": "Read one contact list by UUID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ConstantContactGetContactListPython"

    def get_steps(self) -> dex.StepList[GetContactListInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:constantcontact group-label:"Constant Contact"
# dex:explanation text:"Return the listed result."
class _ListContactListsCompleted(dex.Step[QueryResult[ContactListsPage]]):
    def get_step_type(self) -> str:
        return "ConstantContactListContactListsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContactListsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContactListsFlow(dex.Flow[ListContactListsInput]):
    """Read a bounded collection of contact lists, optionally by exact name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListContactListsCompleted()
        self._operation = new_list_contact_lists_step(
            step_type="ConstantContactListContactLists",
            step_input_type=ListContactListsInput,
            annotations={
                "groupId": "constantcontact",
                "groupLabel": "Constant Contact",
                "explanation": "Read a bounded collection of contact lists, optionally by exact name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ConstantContactListContactListsPython"

    def get_steps(self) -> dex.StepList[ListContactListsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:constantcontact group-label:"Constant Contact"
# dex:explanation text:"Return the created result."
class _CreateContactListCompleted(dex.Step[MutationResult[ContactListMetadata]]):
    def get_step_type(self) -> str:
        return "ConstantContactCreateContactListCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactListMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateContactListFlow(dex.Flow[CreateContactListInput]):
    """Create one named contact list."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateContactListCompleted()
        self._operation = new_create_contact_list_step(
            step_type="ConstantContactCreateContactList",
            step_input_type=CreateContactListInput,
            annotations={
                "groupId": "constantcontact",
                "groupLabel": "Constant Contact",
                "explanation": "Create one named contact list.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ConstantContactCreateContactListPython"

    def get_steps(self) -> dex.StepList[CreateContactListInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:constantcontact group-label:"Constant Contact"
# dex:explanation text:"Return the updated result."
class _UpdateContactListCompleted(dex.Step[MutationResult[ContactListMetadata]]):
    def get_step_type(self) -> str:
        return "ConstantContactUpdateContactListCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactListMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateContactListFlow(dex.Flow[UpdateContactListInput]):
    """Replace the name, description, and favorite state of one list."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateContactListCompleted()
        self._operation = new_update_contact_list_step(
            step_type="ConstantContactUpdateContactList",
            step_input_type=UpdateContactListInput,
            annotations={
                "groupId": "constantcontact",
                "groupLabel": "Constant Contact",
                "explanation": "Replace the name, description, and favorite state of one list.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ConstantContactUpdateContactListPython"

    def get_steps(self) -> dex.StepList[UpdateContactListInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:constantcontact group-label:"Constant Contact"
# dex:explanation text:"Return the accepted result."
class _DeleteContactListCompleted(dex.Step[MutationResult[DeleteContactListOutput]]):
    def get_step_type(self) -> str:
        return "ConstantContactDeleteContactListCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[DeleteContactListOutput]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteContactListFlow(dex.Flow[DeleteContactListInput]):
    """Request asynchronous deletion of one contact list."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteContactListCompleted()
        self._operation = new_delete_contact_list_step(
            step_type="ConstantContactDeleteContactList",
            step_input_type=DeleteContactListInput,
            annotations={
                "groupId": "constantcontact",
                "groupLabel": "Constant Contact",
                "explanation": "Request asynchronous deletion of one contact list.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            accepted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ConstantContactDeleteContactListPython"

    def get_steps(self) -> dex.StepList[DeleteContactListInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
