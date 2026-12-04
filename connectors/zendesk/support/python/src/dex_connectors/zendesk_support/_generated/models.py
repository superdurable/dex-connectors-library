# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from datetime import UTC, datetime
from typing import Any

from .timestamps import parse_go_datetime, validate_go_datetime

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# ListTicketsInput selects one cursor page of tickets visible to the connection's agent.
@dataclass(frozen=True, slots=True)
class ListTicketsInput:
    # PageSize is 1 through 100; zero uses 25.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Cursor is the NextCursor from a previous page; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListTicketsInput, '__module__', 'dex_connectors.zendesk_support.models')


# Ticket is the connector's view of one Zendesk ticket. Zendesk's API URL,
# satisfaction rating, custom fields, collaborators, and via source details are
# omitted. Zero IDs mean Zendesk reported no value, such as an unassigned ticket.
@dataclass(frozen=True, slots=True)
class Ticket:
    # ID is the Zendesk ticket ID.
    id: int = 0
    # AgentURL opens the ticket in Agent Workspace, such as https://acme.zendesk.com/agent/tickets/35436.
    agent_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'agentUrl'})
    # Subject is the ticket subject; Zendesk allows tickets created by API or email without one.
    subject: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Description is the first comment's text. searchTickets leaves it empty to keep pages small.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # IsDescriptionTruncated reports that Description was cut at MaxTextBytes.
    is_description_truncated: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isDescriptionTruncated', 'dex_json_omit_default': True})
    # Status is Zendesk's status value.
    status: str = _dataclass_field(kw_only=True)
    # CustomStatusID is the custom ticket status when the account enables custom statuses.
    custom_status_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'customStatusId', 'dex_json_omit_default': True})
    # Priority is Zendesk's priority value, or empty when the ticket has none.
    priority: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Type is Zendesk's ticket type, or empty when the ticket has none.
    type: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # RequesterID is the user who asked for support.
    requester_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'requesterId', 'dex_json_omit_default': True})
    # SubmitterID is the user who created the ticket and authored its first comment.
    submitter_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'submitterId', 'dex_json_omit_default': True})
    # AssigneeID is the assigned agent, or zero when the ticket is unassigned.
    assignee_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'assigneeId', 'dex_json_omit_default': True})
    # GroupID is the assigned group, or zero.
    group_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'groupId', 'dex_json_omit_default': True})
    # OrganizationID is the requester's organization for this ticket, or zero.
    organization_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'organizationId', 'dex_json_omit_default': True})
    # BrandID is the brand the ticket belongs to, or zero.
    brand_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'brandId', 'dex_json_omit_default': True})
    # Tags lists the ticket's tags in Zendesk's order.
    tags: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # ExternalID is the application correlation ID stored on the ticket; Zendesk does not require it to be unique.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId', 'dex_json_omit_default': True})
    # Channel is how the ticket was created, such as api, email, or web.
    channel: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # CreatedAt is when the ticket was created.
    created_at: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'createdAt', 'dex_json_format': 'rfc3339'})
    # UpdatedAt is when a ticket event last changed the ticket, at Zendesk's one-second precision.
    updated_at: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'updatedAt', 'dex_json_format': 'rfc3339'})
    # DueAt is a task ticket's due time.
    due_at: datetime | None = _dataclass_field(default=None, metadata={'dex_json_name': 'dueAt', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})

    def __post_init__(self) -> None:
        if isinstance(self.created_at, str):
            object.__setattr__(self, 'created_at', parse_go_datetime(self.created_at, 'created_at'))
        elif self.created_at is not None:
            validate_go_datetime(self.created_at, 'created_at')
        if isinstance(self.updated_at, str):
            object.__setattr__(self, 'updated_at', parse_go_datetime(self.updated_at, 'updated_at'))
        elif self.updated_at is not None:
            validate_go_datetime(self.updated_at, 'updated_at')
        if isinstance(self.due_at, str):
            object.__setattr__(self, 'due_at', parse_go_datetime(self.due_at, 'due_at'))
        elif self.due_at is not None:
            validate_go_datetime(self.due_at, 'due_at')


setattr(Ticket, '__module__', 'dex_connectors.zendesk_support.models')


# ListTicketsOutput is one cursor page of tickets.
@dataclass(frozen=True, slots=True)
class ListTicketsOutput:
    # Tickets are tickets visible on this page.
    tickets: tuple[Ticket, ...] = ()
    # NextCursor is blank when no later page is available.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'tickets', _replace_nil_slices(self.tickets, 1))


ListTicketsOutput.__annotations__['tickets'] = tuple[Ticket, ...] | None
ListTicketsOutput.__dataclass_fields__['tickets'].type = tuple[Ticket, ...] | None
setattr(ListTicketsOutput, '__module__', 'dex_connectors.zendesk_support.models')


# DeleteTicketInput selects one ticket for soft deletion.
@dataclass(frozen=True, slots=True)
class DeleteTicketInput:
    # TicketID is the positive Zendesk ticket ID.
    ticket_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'ticketId'})


setattr(DeleteTicketInput, '__module__', 'dex_connectors.zendesk_support.models')


# DeleteTicketOutput identifies the soft-deleted ticket.
@dataclass(frozen=True, slots=True)
class DeleteTicketOutput:
    # TicketID is the deleted ticket's ID.
    ticket_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'ticketId'})


setattr(DeleteTicketOutput, '__module__', 'dex_connectors.zendesk_support.models')


# RecoverSuspendedTicketInput identifies one suspended ticket to recover.
@dataclass(frozen=True, slots=True)
class RecoverSuspendedTicketInput:
    # SuspendedTicketID is the positive ID of the suspended ticket, not its eventual ticket ID.
    suspended_ticket_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'suspendedTicketId'})


setattr(RecoverSuspendedTicketInput, '__module__', 'dex_connectors.zendesk_support.models')


# RecoverSuspendedTicketOutput contains the recovered ticket.
@dataclass(frozen=True, slots=True)
class RecoverSuspendedTicketOutput:
    # Ticket is the ticket Zendesk recovered or a confirmed earlier recovery.
    ticket: Ticket


setattr(RecoverSuspendedTicketOutput, '__module__', 'dex_connectors.zendesk_support.models')


# ListTicketFieldsInput selects a cursor page of ticket fields.
@dataclass(frozen=True, slots=True)
class ListTicketFieldsInput:
    # PageSize is 1 through 100; zero uses 25.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Cursor is the NextCursor from a prior page; blank begins at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListTicketFieldsInput, '__module__', 'dex_connectors.zendesk_support.models')


# TicketField is safe ticket-field metadata returned by Zendesk.
@dataclass(frozen=True, slots=True)
class TicketField:
    # ID is the stable Zendesk ticket-field ID.
    id: int = 0
    # Title is the name agents see in Zendesk.
    title: str = ''
    # Type is the Zendesk field type, such as subject or text.
    type: str = ''
    # Active reports whether the field is currently enabled.
    active: bool = False
    # Required reports whether agents must supply this field.
    required: bool = False


setattr(TicketField, '__module__', 'dex_connectors.zendesk_support.models')


# ListTicketFieldsOutput contains one field page and its next cursor.
@dataclass(frozen=True, slots=True)
class ListTicketFieldsOutput:
    # Fields is the ticket-field metadata on this page.
    fields: tuple[TicketField, ...] = ()
    # NextCursor is blank when no later page exists.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'fields', _replace_nil_slices(self.fields, 1))


ListTicketFieldsOutput.__annotations__['fields'] = tuple[TicketField, ...] | None
ListTicketFieldsOutput.__dataclass_fields__['fields'].type = tuple[TicketField, ...] | None
setattr(ListTicketFieldsOutput, '__module__', 'dex_connectors.zendesk_support.models')


# GetTicketFieldInput identifies one ticket field.
@dataclass(frozen=True, slots=True)
class GetTicketFieldInput:
    # FieldID is the positive Zendesk ticket-field ID.
    field_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'fieldId'})


setattr(GetTicketFieldInput, '__module__', 'dex_connectors.zendesk_support.models')


# GetTicketFieldOutput contains the requested field.
@dataclass(frozen=True, slots=True)
class GetTicketFieldOutput:
    # Field is the safe ticket-field metadata.
    field: TicketField = _dataclass_field(default_factory=TicketField)


setattr(GetTicketFieldOutput, '__module__', 'dex_connectors.zendesk_support.models')


# ListUsersInput selects one cursor page of users.
@dataclass(frozen=True, slots=True)
class ListUsersInput:
    # PageSize is 1 through 100; zero uses 25.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Cursor is the previous page's NextCursor; blank begins at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListUsersInput, '__module__', 'dex_connectors.zendesk_support.models')


# User is the end-user profile data this connector returns to a Flow.
@dataclass(frozen=True, slots=True)
class User:
    # ID is the positive Zendesk user ID.
    id: int = 0
    # Name is the user's display name.
    name: str = ''
    # Email is the user's primary email when one is available.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ExternalID is the account-unique application identifier when assigned.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId', 'dex_json_omit_default': True})
    # Role is the Zendesk role, usually end-user.
    role: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # OrganizationID is the default organization ID when assigned.
    organization_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'organizationId', 'dex_json_omit_default': True})
    # Phone is the user's phone number when one is available.
    phone: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Tags are the user's Zendesk tags when user tagging is enabled.
    tags: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Suspended reports whether the user is suspended.
    suspended: bool = False


setattr(User, '__module__', 'dex_connectors.zendesk_support.models')


# ListUsersOutput contains one user page.
@dataclass(frozen=True, slots=True)
class ListUsersOutput:
    # Users is the page of users visible to the agent.
    users: tuple[User, ...] = ()
    # NextCursor is blank when no later page exists.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'users', _replace_nil_slices(self.users, 1))


ListUsersOutput.__annotations__['users'] = tuple[User, ...] | None
ListUsersOutput.__dataclass_fields__['users'].type = tuple[User, ...] | None
setattr(ListUsersOutput, '__module__', 'dex_connectors.zendesk_support.models')


# GetUserInput identifies one user by ID.
@dataclass(frozen=True, slots=True)
class GetUserInput:
    # UserID is the positive Zendesk user ID.
    user_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'userId'})


setattr(GetUserInput, '__module__', 'dex_connectors.zendesk_support.models')


# GetUserOutput contains one user.
@dataclass(frozen=True, slots=True)
class GetUserOutput:
    # User is the requested user.
    user: User = _dataclass_field(default_factory=User)


setattr(GetUserOutput, '__module__', 'dex_connectors.zendesk_support.models')


# SearchUsersInput selects one offset page of users matching a Zendesk query.
@dataclass(frozen=True, slots=True)
class SearchUsersInput:
    # Query is a nonempty Zendesk user search term or expression.
    query: str = ''
    # Page is 1 through 400; zero begins at page 1.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PageSize is 1 through 100; zero uses 25.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(SearchUsersInput, '__module__', 'dex_connectors.zendesk_support.models')


# SearchUsersOutput contains one search page.
@dataclass(frozen=True, slots=True)
class SearchUsersOutput:
    # Users are the matched users on this page.
    users: tuple[User, ...] = ()
    # NextPage is zero when no later page exists.
    next_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'nextPage'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'users', _replace_nil_slices(self.users, 1))


SearchUsersOutput.__annotations__['users'] = tuple[User, ...] | None
SearchUsersOutput.__dataclass_fields__['users'].type = tuple[User, ...] | None
setattr(SearchUsersOutput, '__module__', 'dex_connectors.zendesk_support.models')


# CreateUserInput creates an end user with an optional account-unique application identifier.
@dataclass(frozen=True, slots=True)
class CreateUserInput:
    # Name is the end user's nonempty display name.
    name: str = ''
    # Email is one bare email address.
    email: str = ''
    # ExternalID is a stable account-unique identifier; blank derives one from the Dex call ID.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId', 'dex_json_omit_default': True})


setattr(CreateUserInput, '__module__', 'dex_connectors.zendesk_support.models')


# CreateUserOutput contains the created or confirmed end user.
@dataclass(frozen=True, slots=True)
class CreateUserOutput:
    # User is the end user Zendesk returned.
    user: User = _dataclass_field(default_factory=User)


setattr(CreateUserOutput, '__module__', 'dex_connectors.zendesk_support.models')


# UpdateUserInput replaces selected fields of one end user.
@dataclass(frozen=True, slots=True)
class UpdateUserInput:
    # UserID is the positive Zendesk user ID.
    user_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'userId'})
    # Name replaces the display name when supplied.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Phone replaces the phone number when supplied.
    phone: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Tags replaces all user tags when supplied.
    tags: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Suspended replaces the suspension state when supplied.
    suspended: bool | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if self.tags is not None:
            object.__setattr__(self, 'tags', _replace_nil_slices(self.tags, 1))


UpdateUserInput.__annotations__['tags'] = tuple[str, ...] | None
UpdateUserInput.__dataclass_fields__['tags'].type = tuple[str, ...] | None
setattr(UpdateUserInput, '__module__', 'dex_connectors.zendesk_support.models')


# UpdateUserOutput contains the updated user.
@dataclass(frozen=True, slots=True)
class UpdateUserOutput:
    # User is the user Zendesk returned after the update.
    user: User = _dataclass_field(default_factory=User)


setattr(UpdateUserOutput, '__module__', 'dex_connectors.zendesk_support.models')


# DeleteUserInput identifies a user for deletion.
@dataclass(frozen=True, slots=True)
class DeleteUserInput:
    # UserID is the positive Zendesk user ID.
    user_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'userId'})


setattr(DeleteUserInput, '__module__', 'dex_connectors.zendesk_support.models')


# DeleteUserOutput identifies the deleted user.
@dataclass(frozen=True, slots=True)
class DeleteUserOutput:
    # UserID is the deleted user ID.
    user_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'userId'})


setattr(DeleteUserOutput, '__module__', 'dex_connectors.zendesk_support.models')


# ListOrganizationsInput selects one cursor page of organizations.
@dataclass(frozen=True, slots=True)
class ListOrganizationsInput:
    # PageSize is 1 through 100; zero uses 25.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Cursor is a previous NextCursor; blank begins at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListOrganizationsInput, '__module__', 'dex_connectors.zendesk_support.models')


# Organization is the safe organization metadata returned to a Flow.
@dataclass(frozen=True, slots=True)
class Organization:
    # ID is the positive Zendesk organization ID.
    id: int = 0
    # Name is the organization's Zendesk name.
    name: str = ''
    # ExternalID is the optional account-unique application identifier.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId', 'dex_json_omit_default': True})
    # DomainNames are domains associated with the organization.
    domain_names: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'domainNames', 'dex_json_omit_default': True})
    # Tags are the organization's routing tags.
    tags: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # GroupID is the default ticket group when assigned.
    group_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'groupId', 'dex_json_omit_default': True})
    # SharedTickets reports whether members can see each other's tickets.
    shared_tickets: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'sharedTickets'})
    # SharedComments reports whether members can see each other's comments.
    shared_comments: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'sharedComments'})


setattr(Organization, '__module__', 'dex_connectors.zendesk_support.models')


# ListOrganizationsOutput contains one organization page.
@dataclass(frozen=True, slots=True)
class ListOrganizationsOutput:
    # Organizations are visible on this page.
    organizations: tuple[Organization, ...] = ()
    # NextCursor is blank when no later page exists.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'organizations', _replace_nil_slices(self.organizations, 1))


ListOrganizationsOutput.__annotations__['organizations'] = tuple[Organization, ...] | None
ListOrganizationsOutput.__dataclass_fields__['organizations'].type = tuple[Organization, ...] | None
setattr(ListOrganizationsOutput, '__module__', 'dex_connectors.zendesk_support.models')


# CountOrganizationsInput requires no parameters.
@dataclass(frozen=True, slots=True)
class CountOrganizationsInput:
    pass


setattr(CountOrganizationsInput, '__module__', 'dex_connectors.zendesk_support.models')


# CountOrganizationsOutput contains Zendesk's approximate count.
@dataclass(frozen=True, slots=True)
class CountOrganizationsOutput:
    # Count may lag when an account has more than 100000 organizations.
    count: int = 0


setattr(CountOrganizationsOutput, '__module__', 'dex_connectors.zendesk_support.models')


# GetOrganizationInput selects one organization.
@dataclass(frozen=True, slots=True)
class GetOrganizationInput:
    # OrganizationID is the positive Zendesk organization ID.
    organization_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'organizationId'})


setattr(GetOrganizationInput, '__module__', 'dex_connectors.zendesk_support.models')


# GetOrganizationOutput contains one organization.
@dataclass(frozen=True, slots=True)
class GetOrganizationOutput:
    # Organization is the requested organization.
    organization: Organization = _dataclass_field(default_factory=Organization)


setattr(GetOrganizationOutput, '__module__', 'dex_connectors.zendesk_support.models')


# GetOrganizationRelatedInput selects an organization for related counts.
@dataclass(frozen=True, slots=True)
class GetOrganizationRelatedInput:
    # OrganizationID is the positive Zendesk organization ID.
    organization_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'organizationId'})


setattr(GetOrganizationRelatedInput, '__module__', 'dex_connectors.zendesk_support.models')


# GetOrganizationRelatedOutput contains related ticket and user counts.
@dataclass(frozen=True, slots=True)
class GetOrganizationRelatedOutput:
    # TicketsCount is the count of tickets for the organization.
    tickets_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'ticketsCount'})
    # UsersCount is the count of users in the organization.
    users_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'usersCount'})


setattr(GetOrganizationRelatedOutput, '__module__', 'dex_connectors.zendesk_support.models')


# ListUserOrganizationsInput selects an organization's cursor page for a user.
@dataclass(frozen=True, slots=True)
class ListUserOrganizationsInput:
    # UserID is the positive Zendesk user ID.
    user_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'userId'})
    # PageSize is 1 through 100; zero uses 25.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Cursor is a prior NextCursor; blank begins at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListUserOrganizationsInput, '__module__', 'dex_connectors.zendesk_support.models')


# ListUserOrganizationsOutput contains one user-organization page.
@dataclass(frozen=True, slots=True)
class ListUserOrganizationsOutput:
    # Organizations are associated with the selected user.
    organizations: tuple[Organization, ...] = ()
    # NextCursor is blank when no later page exists.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'organizations', _replace_nil_slices(self.organizations, 1))


ListUserOrganizationsOutput.__annotations__['organizations'] = tuple[Organization, ...] | None
ListUserOrganizationsOutput.__dataclass_fields__['organizations'].type = tuple[Organization, ...] | None
setattr(ListUserOrganizationsOutput, '__module__', 'dex_connectors.zendesk_support.models')


# GetUserRelatedInput selects a user for related counts.
@dataclass(frozen=True, slots=True)
class GetUserRelatedInput:
    # UserID is the positive Zendesk user ID.
    user_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'userId'})


setattr(GetUserRelatedInput, '__module__', 'dex_connectors.zendesk_support.models')


# GetUserRelatedOutput contains ticket and subscription counts for a user.
@dataclass(frozen=True, slots=True)
class GetUserRelatedOutput:
    # AssignedTickets counts tickets assigned to the user.
    assigned_tickets: int = _dataclass_field(default=0, metadata={'dex_json_name': 'assignedTickets'})
    # RequestedTickets counts tickets requested by the user.
    requested_tickets: int = _dataclass_field(default=0, metadata={'dex_json_name': 'requestedTickets'})
    # CCDTickets counts tickets on which the user is a collaborator.
    ccd_tickets: int = _dataclass_field(default=0, metadata={'dex_json_name': 'ccdTickets'})
    # OrganizationSubscriptions counts organizations the user subscribes to.
    organization_subscriptions: int = _dataclass_field(default=0, metadata={'dex_json_name': 'organizationSubscriptions'})


setattr(GetUserRelatedOutput, '__module__', 'dex_connectors.zendesk_support.models')


# CreateOrganizationInput creates an organization with an optional application identifier.
@dataclass(frozen=True, slots=True)
class CreateOrganizationInput:
    # Name is the nonempty Zendesk organization name.
    name: str = ''
    # ExternalID is account-unique; blank derives one from the Dex call ID.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId', 'dex_json_omit_default': True})
    # DomainNames are domains Zendesk uses for automatic organization matching.
    domain_names: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_name': 'domainNames', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if self.domain_names is not None:
            object.__setattr__(self, 'domain_names', _replace_nil_slices(self.domain_names, 1))


CreateOrganizationInput.__annotations__['domain_names'] = tuple[str, ...] | None
CreateOrganizationInput.__dataclass_fields__['domain_names'].type = tuple[str, ...] | None
setattr(CreateOrganizationInput, '__module__', 'dex_connectors.zendesk_support.models')


# CreateOrganizationOutput contains the created or confirmed organization.
@dataclass(frozen=True, slots=True)
class CreateOrganizationOutput:
    # Organization is the organization Zendesk returned.
    organization: Organization = _dataclass_field(default_factory=Organization)


setattr(CreateOrganizationOutput, '__module__', 'dex_connectors.zendesk_support.models')


# UpdateOrganizationInput replaces selected organization fields.
@dataclass(frozen=True, slots=True)
class UpdateOrganizationInput:
    # OrganizationID is the positive Zendesk organization ID.
    organization_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'organizationId'})
    # Name replaces the organization name when supplied.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # DomainNames replaces domain matching rules when supplied.
    domain_names: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_name': 'domainNames', 'dex_json_omit_default': True})
    # Tags replaces organization tags when supplied.
    tags: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # GroupID replaces the default ticket group when supplied.
    group_id: int | None = _dataclass_field(default=None, metadata={'dex_json_name': 'groupId', 'dex_json_omit_default': True})
    # SharedTickets replaces the member ticket-sharing setting when supplied.
    shared_tickets: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'sharedTickets', 'dex_json_omit_default': True})
    # SharedComments replaces the member comment-sharing setting when supplied.
    shared_comments: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'sharedComments', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if self.domain_names is not None:
            object.__setattr__(self, 'domain_names', _replace_nil_slices(self.domain_names, 1))
        if self.tags is not None:
            object.__setattr__(self, 'tags', _replace_nil_slices(self.tags, 1))


UpdateOrganizationInput.__annotations__['domain_names'] = tuple[str, ...] | None
UpdateOrganizationInput.__dataclass_fields__['domain_names'].type = tuple[str, ...] | None
UpdateOrganizationInput.__annotations__['tags'] = tuple[str, ...] | None
UpdateOrganizationInput.__dataclass_fields__['tags'].type = tuple[str, ...] | None
setattr(UpdateOrganizationInput, '__module__', 'dex_connectors.zendesk_support.models')


# UpdateOrganizationOutput contains the updated organization.
@dataclass(frozen=True, slots=True)
class UpdateOrganizationOutput:
    # Organization is the organization Zendesk returned after the update.
    organization: Organization = _dataclass_field(default_factory=Organization)


setattr(UpdateOrganizationOutput, '__module__', 'dex_connectors.zendesk_support.models')


# DeleteOrganizationInput identifies an organization for deletion.
@dataclass(frozen=True, slots=True)
class DeleteOrganizationInput:
    # OrganizationID is the positive Zendesk organization ID.
    organization_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'organizationId'})


setattr(DeleteOrganizationInput, '__module__', 'dex_connectors.zendesk_support.models')


# DeleteOrganizationOutput identifies the deleted organization.
@dataclass(frozen=True, slots=True)
class DeleteOrganizationOutput:
    # OrganizationID is the deleted organization's ID.
    organization_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'organizationId'})


setattr(DeleteOrganizationOutput, '__module__', 'dex_connectors.zendesk_support.models')


# SearchTicketsInput selects tickets with typed filters that the connector turns
# into one Zendesk search query. Different filters narrow each other; several
# statuses or several tags match any of them. At least one filter is required.
@dataclass(frozen=True, slots=True)
class SearchTicketsInput:
    # Statuses matches tickets in any of these Zendesk statuses. Empty matches every status.
    statuses: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # RequesterEmail matches tickets whose requester has this email address, such as jane@example.com.
    requester_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'requesterEmail', 'dex_json_omit_default': True})
    # Tags matches tickets carrying any of these lowercase tags.
    tags: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # UpdatedSince matches tickets updated at or after this RFC 3339 instant with an explicit
    # offset, such as 2026-01-21T00:00:00Z. Blank applies no time filter.
    updated_since: str = _dataclass_field(default='', metadata={'dex_json_name': 'updatedSince', 'dex_json_omit_default': True})
    # Text holds up to 32 plain keywords that must all appear in the ticket's subject,
    # description, or comments. Search operators such as : < > = " * and a leading - or +
    # are rejected, so the text cannot change the other filters. Blank matches any text.
    text: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PageSize is 1 to MaxSearchPageSize tickets; zero uses DefaultSearchPageSize.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Cursor is a previous page's NextCursor. Zendesk expires it one hour after that page was returned.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(SearchTicketsInput, '__module__', 'dex_connectors.zendesk_support.models')


# SearchTicketsOutput is one page of matching tickets. Zendesk's export search orders
# results by creation time and indexes new or changed tickets within a few minutes,
# so a page can omit a change made moments earlier.
@dataclass(frozen=True, slots=True)
class SearchTicketsOutput:
    # Tickets lists the matching tickets without their Description.
    tickets: tuple[Ticket, ...] = ()
    # NextCursor reads the next page; it is empty on the last page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'tickets', _replace_nil_slices(self.tickets, 1))


SearchTicketsOutput.__annotations__['tickets'] = tuple[Ticket, ...] | None
SearchTicketsOutput.__dataclass_fields__['tickets'].type = tuple[Ticket, ...] | None
setattr(SearchTicketsOutput, '__module__', 'dex_connectors.zendesk_support.models')


# GetTicketInput names one ticket and how many of its latest comments to return.
@dataclass(frozen=True, slots=True)
class GetTicketInput:
    # TicketID is the Zendesk ticket ID.
    ticket_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'ticketId'})
    # LatestCommentLimit is 1 to MaxLatestCommentLimit; zero uses DefaultLatestCommentLimit.
    latest_comment_limit: int = _dataclass_field(default=0, metadata={'dex_json_name': 'latestCommentLimit', 'dex_json_omit_default': True})


setattr(GetTicketInput, '__module__', 'dex_connectors.zendesk_support.models')


# TicketUser is the connector's view of a Zendesk user.
@dataclass(frozen=True, slots=True)
class TicketUser:
    # ID is the Zendesk user ID.
    id: int = 0
    # Name is the user's display name.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Email is the user's primary email address, or empty when Zendesk has none.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Role is Zendesk's role value, such as end-user, agent, or admin.
    role: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(TicketUser, '__module__', 'dex_connectors.zendesk_support.models')


# TicketComment is one public reply or internal note.
@dataclass(frozen=True, slots=True)
class TicketComment:
    # ID is the Zendesk comment ID.
    id: int = 0
    # AuthorID is the user who wrote the comment.
    author_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'authorId', 'dex_json_omit_default': True})
    # IsPublic is true for a public reply the requester can see and false for an internal note.
    is_public: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isPublic'})
    # Body is the comment as plain text.
    body: str = ''
    # IsBodyTruncated reports that Body was cut at MaxTextBytes.
    is_body_truncated: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isBodyTruncated', 'dex_json_omit_default': True})
    # CreatedAt is when the comment was added.
    created_at: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'createdAt', 'dex_json_format': 'rfc3339'})

    def __post_init__(self) -> None:
        if isinstance(self.created_at, str):
            object.__setattr__(self, 'created_at', parse_go_datetime(self.created_at, 'created_at'))
        elif self.created_at is not None:
            validate_go_datetime(self.created_at, 'created_at')


setattr(TicketComment, '__module__', 'dex_connectors.zendesk_support.models')


# TicketDetails is one ticket with its requester and latest comments.
@dataclass(frozen=True, slots=True)
class TicketDetails:
    # Ticket is the ticket, including its description.
    ticket: Ticket
    # Requester is the ticket's requester, or nil when Zendesk did not return the user.
    requester: TicketUser | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # LatestComments lists the newest comments first, public replies and internal notes alike.
    latest_comments: tuple[TicketComment, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'latestComments'})
    # HasOlderComments reports that the ticket has comments older than LatestComments.
    has_older_comments: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasOlderComments', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'latest_comments', _replace_nil_slices(self.latest_comments, 1))


TicketDetails.__annotations__['latest_comments'] = tuple[TicketComment, ...] | None
TicketDetails.__dataclass_fields__['latest_comments'].type = tuple[TicketComment, ...] | None
setattr(TicketDetails, '__module__', 'dex_connectors.zendesk_support.models')


# TicketCommentInput is one comment to add to a ticket.
@dataclass(frozen=True, slots=True)
class TicketCommentInput:
    # Body is the plain-text comment. It is required and is sent as Zendesk's body, so HTML is not rendered.
    body: str = ''
    # IsInternalNote adds the comment as an internal note that only agents can see; false adds a public reply
    # that Zendesk may email to the requester.
    is_internal_note: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isInternalNote', 'dex_json_omit_default': True})


setattr(TicketCommentInput, '__module__', 'dex_connectors.zendesk_support.models')


# TicketRequesterInput identifies the requester by email. Zendesk uses an existing
# user with that address or, when the account allows it, creates one named Name.
@dataclass(frozen=True, slots=True)
class TicketRequesterInput:
    # Email is one bare address such as jane@example.com.
    email: str = ''
    # Name is used only when Zendesk creates a new user; blank lets Zendesk derive one.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(TicketRequesterInput, '__module__', 'dex_connectors.zendesk_support.models')


# CreateTicketInput is one new ticket and its first comment. Zero IDs and empty
# enums leave the field to Zendesk's defaults and the account's triggers.
@dataclass(frozen=True, slots=True)
class CreateTicketInput:
    # Subject is the ticket subject. It is required.
    subject: str = ''
    # Comment is the first comment, which also becomes the ticket description.
    comment: TicketCommentInput = _dataclass_field(default_factory=TicketCommentInput)
    # Requester is the customer asking for help. Nil makes the connection's agent the requester.
    requester: TicketRequesterInput | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Priority is a Zendesk priority, or empty for none.
    priority: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Type is a Zendesk ticket type, or empty for none.
    type: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Tags are lowercase tags set on the new ticket; account triggers may add more.
    tags: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # GroupID assigns the ticket to a group, or zero for none.
    group_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'groupId', 'dex_json_omit_default': True})
    # AssigneeID assigns the ticket to an agent, or zero for none.
    assignee_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'assigneeId', 'dex_json_omit_default': True})
    # BrandID places the ticket in a brand, or zero for the account's default brand.
    brand_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'brandId', 'dex_json_omit_default': True})
    # ExternalID stores an application correlation ID; Zendesk does not enforce uniqueness.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId', 'dex_json_omit_default': True})


setattr(CreateTicketInput, '__module__', 'dex_connectors.zendesk_support.models')


# CreateTicketOutput is the created ticket.
@dataclass(frozen=True, slots=True)
class CreateTicketOutput:
    # Ticket is the ticket Zendesk created or, for a replayed request, created earlier for this Step.
    ticket: Ticket
    # WasIdempotentReplay reports that Zendesk returned the earlier response cached under the
    # Step's Idempotency-Key instead of creating a ticket.
    was_idempotent_replay: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'wasIdempotentReplay', 'dex_json_omit_default': True})


setattr(CreateTicketOutput, '__module__', 'dex_connectors.zendesk_support.models')


# UpdateTicketInput is one change to an existing ticket. Empty and zero fields
# are left unchanged; this release cannot clear an assignee or group.
@dataclass(frozen=True, slots=True)
class UpdateTicketInput:
    # TicketID is the Zendesk ticket ID.
    ticket_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'ticketId'})
    # Status is the new Zendesk status, or empty to keep it.
    status: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Priority is the new Zendesk priority, or empty to keep it.
    priority: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # AssigneeID assigns an agent, or zero to keep the assignee.
    assignee_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'assigneeId', 'dex_json_omit_default': True})
    # GroupID assigns a group, or zero to keep the group.
    group_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'groupId', 'dex_json_omit_default': True})
    # AddTags adds lowercase tags and keeps the ticket's other tags.
    add_tags: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'addTags', 'dex_json_omit_default': True})
    # RemoveTags removes lowercase tags and keeps the ticket's other tags.
    remove_tags: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'removeTags', 'dex_json_omit_default': True})
    # Comment adds one public reply or internal note, or nil for none.
    comment: TicketCommentInput | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # ExpectedUpdatedAt is the ticket's UpdatedAt as the application last read it, an RFC 3339
    # instant such as 2026-01-28T08:45:00Z. A later change selects conflict; blank writes regardless.
    expected_updated_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'expectedUpdatedAt', 'dex_json_omit_default': True})


setattr(UpdateTicketInput, '__module__', 'dex_connectors.zendesk_support.models')


# UpdateTicketOutput is the ticket after the change.
@dataclass(frozen=True, slots=True)
class UpdateTicketOutput:
    # Ticket is the ticket Zendesk returned after the change, or as read when nothing needed writing.
    ticket: Ticket
    # WasAlreadyApplied reports that an earlier attempt of this Step already wrote the change, or
    # the ticket already held every requested value, so this attempt wrote nothing.
    was_already_applied: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'wasAlreadyApplied', 'dex_json_omit_default': True})


setattr(UpdateTicketOutput, '__module__', 'dex_connectors.zendesk_support.models')


# TicketChangedEvent is one ticket the incremental ticket export reported as created, updated, or
# deleted after the binding's cursor. Several changes made between two polls arrive as one event carrying
# the ticket's latest state.
@dataclass(frozen=True, slots=True)
class TicketChangedEvent:
    # ChangeKind is the derived change kind; see TicketChangeKind.
    change_kind: str = _dataclass_field(metadata={'dex_json_name': 'changeKind'})
    # Ticket is the ticket as the export returned it, with Description cut at MaxTextBytes. A deleted
    # ticket has Status TicketStatusDeleted.
    ticket: Ticket
    # GeneratedAt is Zendesk's generated_timestamp: the last change of the ticket, including system
    # updates that leave UpdatedAt unchanged, at one-second precision. It is zero when Zendesk omits it.
    generated_at: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'generatedAt', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})

    def __post_init__(self) -> None:
        if isinstance(self.generated_at, str):
            object.__setattr__(self, 'generated_at', parse_go_datetime(self.generated_at, 'generated_at'))
        elif self.generated_at is not None:
            validate_go_datetime(self.generated_at, 'generated_at')


setattr(TicketChangedEvent, '__module__', 'dex_connectors.zendesk_support.models')


# TicketChangedTriggerConfiguration is the ticketChanged binding configuration. The Trigger watches the
# whole account, as the connection's administrator sees it; a Flow's accept function narrows deliveries,
# for example to one group or brand. A zero value delivers created and updated tickets only.
@dataclass(frozen=True, slots=True)
class TicketChangedTriggerConfiguration:
    # IncludeDeleted also delivers tickets deleted in Zendesk, as TicketChangeDeleted. False sends
    # exclude_deleted=true, so the export omits deletions. Changing it keeps the binding's position.
    include_deleted: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'includeDeleted', 'dex_json_omit_default': True})


setattr(TicketChangedTriggerConfiguration, '__module__', 'dex_connectors.zendesk_support.models')
