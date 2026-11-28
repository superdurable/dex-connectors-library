# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect one contact's mailing list memberships and applied tags."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.activecampaign import (
    Connection,
    ContactListMembershipsPage,
    ContactTagAssociations,
    ListContactListMembershipsInput,
    ListContactTagsInput,
    new_list_contact_list_memberships_step,
    new_list_contact_tags_step,
)

CONNECTION_NAME = "activecampaign"
_MEMBERSHIPS = dex.Attribute("contact-audience-memberships", ContactListMembershipsPage)


@dataclass(frozen=True, slots=True)
class AudienceSelection:
    """Select a contact and a page of its mailing list memberships."""

    contact_id: str = field(metadata={"dex_json_name": "contactId"})
    offset: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class ContactAudience:
    """The requested membership page and the contact's applied tag identities."""

    memberships: ContactListMembershipsPage
    tags: ContactTagAssociations


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Select the contact and membership page."
class _StartAudience(dex.Step[AudienceSelection]):
    def get_step_type(self) -> str:
        return "StartContactAudience"

    def execute(self, context: dex.Context, input: AudienceSelection) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ListContactListMemberships"),
            ListContactListMembershipsInput(
                contact_id=input.contact_id, offset=input.offset, limit=input.limit
            ),
        )


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Save the membership page before looking up the contact's tags."
class _ReadTags(dex.Step[QueryResult[ContactListMembershipsPage]]):
    def get_step_type(self) -> str:
        return "ReadAudienceTags"

    def execute(
        self, context: dex.Context, input: QueryResult[ContactListMembershipsPage]
    ) -> dex.StepDecision:
        _MEMBERSHIPS.set(context, input.value)
        return dex.go_to(dex.StepRef("ListContactTags"), ListContactTagsInput(input.value.contact_id))


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Return the contact's tags with its saved membership page."
class _CompleteAudience(dex.Step[QueryResult[ContactTagAssociations]]):
    def get_step_type(self) -> str:
        return "CompleteContactAudience"

    def execute(self, context: dex.Context, input: QueryResult[ContactTagAssociations]) -> dex.StepDecision:
        return dex.graceful_complete(ContactAudience(_MEMBERSHIPS.get(context), input.value))


class ContactAudienceFlow(dex.Flow[AudienceSelection]):
    """Read both relationship collections using the named ActiveCampaign connection."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartAudience()
        self.read_tags = _ReadTags()
        self.complete = _CompleteAudience()
        self.memberships = new_list_contact_list_memberships_step(
            step_type="ListContactListMemberships",
            step_input_type=ListContactListMembershipsInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.read_tags,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Read the selected membership page.",
            },
        )
        self.tags = new_list_contact_tags_step(
            step_type="ListContactTags",
            step_input_type=ListContactTagsInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.complete,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Read the selected contact's applied tags.",
            },
        )

    def get_flow_type(self) -> str:
        return "ActiveCampaignContactAudiencePython"

    def get_steps(self) -> dex.StepList[AudienceSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.memberships, self.read_tags, self.tags, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of(_MEMBERSHIPS)
