# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Apply a selected change through a named Basecamp account connection."""

import re
from dataclasses import dataclass, field
from typing import Any

import dex
from dex_connectors.sdk import MutationResult

import dex_connectors.basecamp as basecamp

CONNECTION_NAME = "basecamp"


@dataclass(frozen=True, slots=True)
class ResourceActionRequest:
    """Identify an account resource and the change to apply. Positions are decimal strings."""

    operation: str
    account_id: str = field(metadata={"dex_json_name": "accountId"})
    resource_id: str = field(metadata={"dex_json_name": "resourceId"})
    position: str = ""
    parent_id: str = field(default="", metadata={"dex_json_name": "parentId"})
    person_id: str = field(default="", metadata={"dex_json_name": "personId"})
    name: str = ""
    description: str = ""
    subject: str = ""
    content: str = ""


# dex:group group-id:basecamp group-label:"Basecamp"
# dex:explanation text:"Select the requested change and identify the Basecamp resource."
class _SelectAction(dex.Step[ResourceActionRequest]):
    def get_step_type(self) -> str:
        return "SelectBasecampAction"

    def execute(self, context: dex.Context, input: ResourceActionRequest) -> dex.StepDecision:
        if input.operation in ("repositionTodo", "repositionTodoList") and not re.fullmatch(
            r"[1-9][0-9]{0,18}", input.position
        ):
            return dex.force_fail("Supply a positive decimal position")
        match input.operation:
            case "updateProject":
                return dex.go_to(
                    dex.StepRef("UpdateProject"),
                    basecamp.UpdateProjectInput(
                        input.account_id, input.resource_id, input.name, input.description
                    ),
                )
            case "updateTodoList":
                return dex.go_to(
                    dex.StepRef("UpdateTodoList"),
                    basecamp.UpdateTodoListInput(
                        input.account_id, input.resource_id, input.name, input.description
                    ),
                )
            case "updateMessage":
                return dex.go_to(
                    dex.StepRef("UpdateMessage"),
                    basecamp.UpdateMessageInput(
                        input.account_id, input.resource_id, input.subject, input.content
                    ),
                )
            case "publishMessage":
                return dex.go_to(
                    dex.StepRef("PublishMessage"),
                    basecamp.GetMessageInput(input.account_id, input.resource_id),
                )
            case "grantProjectAccess":
                return dex.go_to(
                    dex.StepRef("GrantProjectAccess"),
                    basecamp.ProjectPersonAccessInput(input.account_id, input.resource_id, input.person_id),
                )
            case "revokeProjectAccess":
                return dex.go_to(
                    dex.StepRef("RevokeProjectAccess"),
                    basecamp.ProjectPersonAccessInput(input.account_id, input.resource_id, input.person_id),
                )
            case "archiveProject":
                return dex.go_to(
                    dex.StepRef("ArchiveProject"),
                    basecamp.GetProjectInput(input.account_id, input.resource_id),
                )
            case "unarchiveProject":
                return dex.go_to(
                    dex.StepRef("UnarchiveProject"),
                    basecamp.GetProjectInput(input.account_id, input.resource_id),
                )
            case "trashProject":
                return dex.go_to(
                    dex.StepRef("TrashProject"), basecamp.GetProjectInput(input.account_id, input.resource_id)
                )
            case "pinMessage":
                return dex.go_to(
                    dex.StepRef("PinMessage"), basecamp.GetMessageInput(input.account_id, input.resource_id)
                )
            case "unpinMessage":
                return dex.go_to(
                    dex.StepRef("UnpinMessage"), basecamp.GetMessageInput(input.account_id, input.resource_id)
                )
            case "trashMessage":
                return dex.go_to(
                    dex.StepRef("TrashMessage"), basecamp.GetMessageInput(input.account_id, input.resource_id)
                )
            case "completeTodo":
                return dex.go_to(
                    dex.StepRef("CompleteTodo"), basecamp.GetTodoInput(input.account_id, input.resource_id)
                )
            case "uncompleteTodo":
                return dex.go_to(
                    dex.StepRef("UncompleteTodo"), basecamp.GetTodoInput(input.account_id, input.resource_id)
                )
            case "trashTodo":
                return dex.go_to(
                    dex.StepRef("TrashTodo"), basecamp.GetTodoInput(input.account_id, input.resource_id)
                )
            case "trashTodoList":
                return dex.go_to(
                    dex.StepRef("TrashTodoList"),
                    basecamp.GetTodoListInput(input.account_id, input.resource_id),
                )
            case "trashScheduleEntry":
                return dex.go_to(
                    dex.StepRef("TrashScheduleEntry"),
                    basecamp.GetScheduleEntryInput(input.account_id, input.resource_id),
                )
            case "repositionTodo":
                return dex.go_to(
                    dex.StepRef("RepositionTodo"),
                    basecamp.RepositionTodoInput(
                        input.account_id, input.resource_id, int(input.position), input.parent_id
                    ),
                )
            case "repositionTodoList":
                return dex.go_to(
                    dex.StepRef("RepositionTodoList"),
                    basecamp.RepositionTodoListInput(
                        input.account_id, input.resource_id, int(input.position)
                    ),
                )
            case _:
                return dex.force_fail("Unknown Basecamp resource action")


# dex:group group-id:basecamp group-label:"Basecamp"
# dex:explanation text:"Return the resource or membership confirmed by Basecamp."
class _ReturnAction(dex.Step[MutationResult[Any]]):
    def get_step_type(self) -> str:
        return "ReturnBasecampAction"

    def execute(self, context: dex.Context, input: MutationResult[Any]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ResourceActionFlow(dex.Flow[ResourceActionRequest]):
    """Apply one requested action using the static Basecamp connection."""

    def __init__(self, connection: basecamp.Connection) -> None:
        self.start = _SelectAction()
        self.complete = _ReturnAction()
        self.update_project = basecamp.new_update_project_step(
            step_type="UpdateProject",
            step_input_type=basecamp.UpdateProjectInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Update project in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=self.complete,
        )
        self.update_todo_list = basecamp.new_update_todo_list_step(
            step_type="UpdateTodoList",
            step_input_type=basecamp.UpdateTodoListInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Update todo list in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=self.complete,
        )
        self.update_message = basecamp.new_update_message_step(
            step_type="UpdateMessage",
            step_input_type=basecamp.UpdateMessageInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Update message in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=self.complete,
        )
        self.publish_message = basecamp.new_publish_message_step(
            step_type="PublishMessage",
            step_input_type=basecamp.GetMessageInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Publish message in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            published=self.complete,
        )
        self.grant_project_access = basecamp.new_grant_project_access_step(
            step_type="GrantProjectAccess",
            step_input_type=basecamp.ProjectPersonAccessInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Grant project access in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            granted=self.complete,
        )
        self.revoke_project_access = basecamp.new_revoke_project_access_step(
            step_type="RevokeProjectAccess",
            step_input_type=basecamp.ProjectPersonAccessInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Revoke project access in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            revoked=self.complete,
        )
        self.archive_project = basecamp.new_archive_project_step(
            step_type="ArchiveProject",
            step_input_type=basecamp.GetProjectInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Archive project in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            archived=self.complete,
        )
        self.unarchive_project = basecamp.new_unarchive_project_step(
            step_type="UnarchiveProject",
            step_input_type=basecamp.GetProjectInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Unarchive project in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            active=self.complete,
        )
        self.trash_project = basecamp.new_trash_project_step(
            step_type="TrashProject",
            step_input_type=basecamp.GetProjectInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Trash project in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            trashed=self.complete,
        )
        self.pin_message = basecamp.new_pin_message_step(
            step_type="PinMessage",
            step_input_type=basecamp.GetMessageInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Pin message in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            pinned=self.complete,
        )
        self.unpin_message = basecamp.new_unpin_message_step(
            step_type="UnpinMessage",
            step_input_type=basecamp.GetMessageInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Unpin message in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            unpinned=self.complete,
        )
        self.trash_message = basecamp.new_trash_message_step(
            step_type="TrashMessage",
            step_input_type=basecamp.GetMessageInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Trash message in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            trashed=self.complete,
        )
        self.complete_todo = basecamp.new_complete_todo_step(
            step_type="CompleteTodo",
            step_input_type=basecamp.GetTodoInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Complete to-do in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            completed=self.complete,
        )
        self.uncomplete_todo = basecamp.new_uncomplete_todo_step(
            step_type="UncompleteTodo",
            step_input_type=basecamp.GetTodoInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Uncomplete to-do in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            active=self.complete,
        )
        self.trash_todo = basecamp.new_trash_todo_step(
            step_type="TrashTodo",
            step_input_type=basecamp.GetTodoInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Trash to-do in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            trashed=self.complete,
        )
        self.trash_todo_list = basecamp.new_trash_todo_list_step(
            step_type="TrashTodoList",
            step_input_type=basecamp.GetTodoListInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Trash to-do list in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            trashed=self.complete,
        )
        self.trash_schedule_entry = basecamp.new_trash_schedule_entry_step(
            step_type="TrashScheduleEntry",
            step_input_type=basecamp.GetScheduleEntryInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Trash schedule entry in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            trashed=self.complete,
        )
        self.reposition_todo = basecamp.new_reposition_todo_step(
            step_type="RepositionTodo",
            step_input_type=basecamp.RepositionTodoInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Reposition to-do in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            repositioned=self.complete,
        )
        self.reposition_todo_list = basecamp.new_reposition_todo_list_step(
            step_type="RepositionTodoList",
            step_input_type=basecamp.RepositionTodoListInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Reposition to-do list in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            repositioned=self.complete,
        )

    def get_flow_type(self) -> str:
        return "BasecampResourceActionPython"

    def get_steps(self) -> dex.StepList[ResourceActionRequest]:
        return dex.StepList.start_step(self.start).other_steps(
            self.update_project,
            self.update_todo_list,
            self.update_message,
            self.publish_message,
            self.grant_project_access,
            self.revoke_project_access,
            self.archive_project,
            self.unarchive_project,
            self.trash_project,
            self.pin_message,
            self.unpin_message,
            self.trash_message,
            self.complete_todo,
            self.uncomplete_todo,
            self.trash_todo,
            self.trash_todo_list,
            self.trash_schedule_entry,
            self.reposition_todo,
            self.reposition_todo_list,
            self.complete,
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
