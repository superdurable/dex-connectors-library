# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Change one tag association or list membership for a selected contact."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.activecampaign import (
    ApplyTagToContactInput,
    Connection,
    RemoveTagFromContactInput,
    SetContactListMembershipInput,
    new_apply_tag_to_contact_step,
    new_remove_tag_from_contact_step,
    new_subscribe_contact_to_list_step,
    new_unsubscribe_contact_from_list_step,
)

CONNECTION_NAME = "activecampaign"


@dataclass(frozen=True, slots=True)
class MembershipSelection:
    """Choose an action and the numeric IDs of the contact and its tag or list."""

    action: str
    contact_id: str = field(metadata={"dex_json_name": "contactId"})
    target_id: str = field(metadata={"dex_json_name": "targetId"})


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Route the contact to the requested tag or list operation."
class _SelectMembershipChange(dex.Step[MembershipSelection]):
    def get_step_type(self) -> str:
        return "SelectMembershipChange"

    def execute(self, context: dex.Context, input: MembershipSelection) -> dex.StepDecision:
        if input.action == "applyTagToContact":
            return dex.go_to(
                dex.StepRef("ApplyTagToContact"),
                ApplyTagToContactInput(contact_id=input.contact_id, tag_id=input.target_id),
            )
        if input.action == "removeTagFromContact":
            return dex.go_to(
                dex.StepRef("RemoveTagFromContact"),
                RemoveTagFromContactInput(contact_id=input.contact_id, tag_id=input.target_id),
            )
        if input.action == "subscribeContactToList":
            return dex.go_to(
                dex.StepRef("SubscribeContactToList"),
                SetContactListMembershipInput(contact_id=input.contact_id, list_id=input.target_id),
            )
        if input.action == "unsubscribeContactFromList":
            return dex.go_to(
                dex.StepRef("UnsubscribeContactFromList"),
                SetContactListMembershipInput(contact_id=input.contact_id, list_id=input.target_id),
            )
        raise ValueError("unknown contact membership action")


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Return the provider-confirmed resource ID and Dex call identity."
class _ReturnMembershipReceipt(dex.Step[MutationResult[dict[str, object]]]):
    def get_step_type(self) -> str:
        return "ReturnMembershipReceipt"

    def execute(self, context: dex.Context, input: MutationResult[dict[str, object]]) -> dex.StepDecision:
        return dex.graceful_complete(input.receipt)


class ContactMembershipFlow(dex.Flow[MembershipSelection]):
    """Change a contact tag or list membership and return the provider receipt."""

    def __init__(self, connection: Connection) -> None:
        self.start = _SelectMembershipChange()
        self.complete = _ReturnMembershipReceipt()
        self.apply_tag_to_contact = new_apply_tag_to_contact_step(
            step_type="ApplyTagToContact",
            step_input_type=ApplyTagToContactInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            applied=dex.StepRef("ReturnMembershipReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Apply an existing tag to a contact.",
            },
        )
        self.remove_tag_from_contact = new_remove_tag_from_contact_step(
            step_type="RemoveTagFromContact",
            step_input_type=RemoveTagFromContactInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            removed=dex.StepRef("ReturnMembershipReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Remove a tag association or confirm its absence.",
            },
        )
        self.subscribe_contact_to_list = new_subscribe_contact_to_list_step(
            step_type="SubscribeContactToList",
            step_input_type=SetContactListMembershipInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            subscribed=dex.StepRef("ReturnMembershipReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Subscribe a contact after checking its current list membership.",
            },
        )
        self.unsubscribe_contact_from_list = new_unsubscribe_contact_from_list_step(
            step_type="UnsubscribeContactFromList",
            step_input_type=SetContactListMembershipInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            unsubscribed=dex.StepRef("ReturnMembershipReceipt"),
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Unsubscribe a contact after checking its current list membership.",
            },
        )

    def get_flow_type(self) -> str:
        return "ActiveCampaignContactMembershipPython"

    def get_steps(self) -> dex.StepList[MembershipSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.apply_tag_to_contact,
            self.remove_tag_from_contact,
            self.subscribe_contact_to_list,
            self.unsubscribe_contact_from_list,
            self.complete,
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
