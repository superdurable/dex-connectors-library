# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CountOrganizationsInput, CountOrganizationsOutput, CreateOrganizationInput, CreateOrganizationOutput, CreateTicketInput, CreateTicketOutput, CreateUserInput, CreateUserOutput, DeleteOrganizationInput, DeleteOrganizationOutput, DeleteTicketInput, DeleteTicketOutput, DeleteUserInput, DeleteUserOutput, GetOrganizationInput, GetOrganizationOutput, GetOrganizationRelatedInput, GetOrganizationRelatedOutput, GetTicketFieldInput, GetTicketFieldOutput, GetTicketInput, GetUserInput, GetUserOutput, GetUserRelatedInput, GetUserRelatedOutput, ListOrganizationsInput, ListOrganizationsOutput, ListTicketFieldsInput, ListTicketFieldsOutput, ListTicketsInput, ListTicketsOutput, ListUserOrganizationsInput, ListUserOrganizationsOutput, ListUsersInput, ListUsersOutput, Organization, RecoverSuspendedTicketInput, RecoverSuspendedTicketOutput, SearchTicketsInput, SearchTicketsOutput, SearchUsersInput, SearchUsersOutput, Ticket, TicketChangedEvent, TicketChangedTriggerConfiguration, TicketComment, TicketCommentInput, TicketDetails, TicketField, TicketRequesterInput, TicketUser, UpdateOrganizationInput, UpdateOrganizationOutput, UpdateTicketInput, UpdateTicketOutput, UpdateUserInput, UpdateUserOutput, User
from .definitions import CONNECTOR_ID, PROVIDER, CONFLICT, COUNTED, COUNT_ORGANIZATIONS_DEFINITION, CREATED, CREATE_ORGANIZATION_DEFINITION, CREATE_TICKET_DEFINITION, CREATE_USER_DEFINITION, DEFECT, DELETED, DELETE_ORGANIZATION_DEFINITION, DELETE_TICKET_DEFINITION, DELETE_USER_DEFINITION, FOUND, GET_ORGANIZATION_DEFINITION, GET_ORGANIZATION_RELATED_DEFINITION, GET_TICKET_DEFINITION, GET_TICKET_FIELD_DEFINITION, GET_USER_DEFINITION, GET_USER_RELATED_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ORGANIZATIONS_DEFINITION, LIST_TICKETS_DEFINITION, LIST_TICKET_FIELDS_DEFINITION, LIST_USERS_DEFINITION, LIST_USER_ORGANIZATIONS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, RECOVERED, RECOVER_SUSPENDED_TICKET_DEFINITION, SEARCHED, SEARCH_TICKETS_DEFINITION, SEARCH_USERS_DEFINITION, UNCERTAIN, UPDATED, UPDATE_ORGANIZATION_DEFINITION, UPDATE_TICKET_DEFINITION, UPDATE_USER_DEFINITION

def list_tickets_listed(value: ListTicketsOutput, failure: Failure | None = None) -> Case[ListTicketsOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_tickets_listed, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_tickets_provider_rejected(value: ListTicketsOutput, failure: Failure | None = None) -> Case[ListTicketsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_tickets_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_tickets_invalid_response(value: ListTicketsOutput, failure: Failure | None = None) -> Case[ListTicketsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_tickets_invalid_response, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_tickets_defect(value: ListTicketsOutput, failure: Failure | None = None) -> Case[ListTicketsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_tickets_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_tickets_retry(failure: Failure, after_seconds: float = 0) -> Case[ListTicketsOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_tickets_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_tickets_listed_default() -> Case[ListTicketsOutput]:
    return Case.paged(LISTED, (ListTicketsOutput(tickets=(Ticket(id=35436, agent_url='https://acme.zendesk.com/agent/tickets/35436', subject='Customer issue', status='open', requester_id=7701, created_at=datetime.fromisoformat("2026-10-21T08:00:00Z".replace('Z', '+00:00')), updated_at=datetime.fromisoformat("2026-10-22T08:00:00Z".replace('Z', '+00:00'))),), next_cursor='cursor-1'), ListTicketsOutput(tickets=(Ticket(id=35437, agent_url='https://acme.zendesk.com/agent/tickets/35437', subject='Follow-up', status='pending', requester_id=7701, created_at=datetime.fromisoformat("2026-10-23T08:00:00Z".replace('Z', '+00:00')), updated_at=datetime.fromisoformat("2026-10-24T08:00:00Z".replace('Z', '+00:00'))),), next_cursor='cursor-2'), ListTicketsOutput(tickets=(), next_cursor='')))

setattr(list_tickets_listed_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_ticket_deleted(value: DeleteTicketOutput, failure: Failure | None = None) -> Case[DeleteTicketOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_ticket_deleted, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_ticket_not_found(value: DeleteTicketOutput, failure: Failure | None = None) -> Case[DeleteTicketOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_ticket_not_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_ticket_provider_rejected(value: DeleteTicketOutput, failure: Failure | None = None) -> Case[DeleteTicketOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_ticket_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_ticket_defect(value: DeleteTicketOutput, failure: Failure | None = None) -> Case[DeleteTicketOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_ticket_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_ticket_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteTicketOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_ticket_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_ticket_deleted_default() -> Case[DeleteTicketOutput]:
    return Case.branch_result(DELETED, DeleteTicketOutput(ticket_id=35436))

setattr(delete_ticket_deleted_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def recover_suspended_ticket_recovered(value: RecoverSuspendedTicketOutput, failure: Failure | None = None) -> Case[RecoverSuspendedTicketOutput]:
    return Case.branch_result(RECOVERED, value, failure)

setattr(recover_suspended_ticket_recovered, '__module__', "dex_connectors.zendesk_support.supportmock")

def recover_suspended_ticket_not_found(value: RecoverSuspendedTicketOutput, failure: Failure | None = None) -> Case[RecoverSuspendedTicketOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(recover_suspended_ticket_not_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def recover_suspended_ticket_provider_rejected(value: RecoverSuspendedTicketOutput, failure: Failure | None = None) -> Case[RecoverSuspendedTicketOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(recover_suspended_ticket_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def recover_suspended_ticket_defect(value: RecoverSuspendedTicketOutput, failure: Failure | None = None) -> Case[RecoverSuspendedTicketOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(recover_suspended_ticket_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def recover_suspended_ticket_uncertain(value: RecoverSuspendedTicketOutput, failure: Failure) -> Case[RecoverSuspendedTicketOutput]:
    return Case.uncertain(value, failure)

setattr(recover_suspended_ticket_uncertain, '__module__', "dex_connectors.zendesk_support.supportmock")

def recover_suspended_ticket_retry(failure: Failure, after_seconds: float = 0) -> Case[RecoverSuspendedTicketOutput]:
    return Case.retry(failure, after_seconds)

setattr(recover_suspended_ticket_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def recover_suspended_ticket_recovered_default() -> Case[RecoverSuspendedTicketOutput]:
    return Case.branch_result(RECOVERED, RecoverSuspendedTicketOutput(ticket=Ticket(id=35436, agent_url='https://acme.zendesk.com/agent/tickets/35436', subject='Customer issue', status='open', requester_id=7701, created_at=datetime.fromisoformat("2026-10-21T08:00:00Z".replace('Z', '+00:00')), updated_at=datetime.fromisoformat("2026-10-22T08:00:00Z".replace('Z', '+00:00')))))

setattr(recover_suspended_ticket_recovered_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_ticket_fields_listed(value: ListTicketFieldsOutput, failure: Failure | None = None) -> Case[ListTicketFieldsOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_ticket_fields_listed, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_ticket_fields_provider_rejected(value: ListTicketFieldsOutput, failure: Failure | None = None) -> Case[ListTicketFieldsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_ticket_fields_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_ticket_fields_invalid_response(value: ListTicketFieldsOutput, failure: Failure | None = None) -> Case[ListTicketFieldsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_ticket_fields_invalid_response, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_ticket_fields_defect(value: ListTicketFieldsOutput, failure: Failure | None = None) -> Case[ListTicketFieldsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_ticket_fields_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_ticket_fields_retry(failure: Failure, after_seconds: float = 0) -> Case[ListTicketFieldsOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_ticket_fields_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_ticket_fields_listed_default() -> Case[ListTicketFieldsOutput]:
    return Case.paged(LISTED, (ListTicketFieldsOutput(fields=(TicketField(id=34, title='Subject', type='subject', active=True, required=True),), next_cursor='cursor-1'), ListTicketFieldsOutput(fields=(TicketField(id=35, title='Priority', type='priority', active=True, required=False),), next_cursor='cursor-2'), ListTicketFieldsOutput(fields=(), next_cursor='')))

setattr(list_ticket_fields_listed_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_ticket_field_found(value: GetTicketFieldOutput, failure: Failure | None = None) -> Case[GetTicketFieldOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_ticket_field_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_ticket_field_not_found(value: GetTicketFieldOutput, failure: Failure | None = None) -> Case[GetTicketFieldOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_ticket_field_not_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_ticket_field_provider_rejected(value: GetTicketFieldOutput, failure: Failure | None = None) -> Case[GetTicketFieldOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_ticket_field_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_ticket_field_invalid_response(value: GetTicketFieldOutput, failure: Failure | None = None) -> Case[GetTicketFieldOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_ticket_field_invalid_response, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_ticket_field_defect(value: GetTicketFieldOutput, failure: Failure | None = None) -> Case[GetTicketFieldOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_ticket_field_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_ticket_field_retry(failure: Failure, after_seconds: float = 0) -> Case[GetTicketFieldOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_ticket_field_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_ticket_field_found_default() -> Case[GetTicketFieldOutput]:
    return Case.branch_result(FOUND, GetTicketFieldOutput(field=TicketField(id=34, title='Subject', type='subject', active=True, required=True)))

setattr(get_ticket_field_found_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_users_listed(value: ListUsersOutput, failure: Failure | None = None) -> Case[ListUsersOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_users_listed, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_users_provider_rejected(value: ListUsersOutput, failure: Failure | None = None) -> Case[ListUsersOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_users_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_users_invalid_response(value: ListUsersOutput, failure: Failure | None = None) -> Case[ListUsersOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_users_invalid_response, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_users_defect(value: ListUsersOutput, failure: Failure | None = None) -> Case[ListUsersOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_users_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_users_retry(failure: Failure, after_seconds: float = 0) -> Case[ListUsersOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_users_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_users_listed_default() -> Case[ListUsersOutput]:
    return Case.paged(LISTED, (ListUsersOutput(users=(User(id=7701, name='Jane Smith', email='jane@acme.example.com', role='end-user'),), next_cursor='cursor-1'), ListUsersOutput(users=(User(id=7702, name='Alex Lee', email='alex@acme.example.com', role='end-user'),), next_cursor='cursor-2'), ListUsersOutput(users=(), next_cursor='')))

setattr(list_users_listed_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_user_found(value: GetUserOutput, failure: Failure | None = None) -> Case[GetUserOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_user_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_user_not_found(value: GetUserOutput, failure: Failure | None = None) -> Case[GetUserOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_user_not_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_user_provider_rejected(value: GetUserOutput, failure: Failure | None = None) -> Case[GetUserOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_user_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_user_invalid_response(value: GetUserOutput, failure: Failure | None = None) -> Case[GetUserOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_user_invalid_response, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_user_defect(value: GetUserOutput, failure: Failure | None = None) -> Case[GetUserOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_user_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_user_retry(failure: Failure, after_seconds: float = 0) -> Case[GetUserOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_user_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_user_found_default() -> Case[GetUserOutput]:
    return Case.branch_result(FOUND, GetUserOutput(user=User(id=7701, name='Jane Smith', email='jane@acme.example.com', role='end-user')))

setattr(get_user_found_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def search_users_searched(value: SearchUsersOutput, failure: Failure | None = None) -> Case[SearchUsersOutput]:
    return Case.branch_result(SEARCHED, value, failure)

setattr(search_users_searched, '__module__', "dex_connectors.zendesk_support.supportmock")

def search_users_provider_rejected(value: SearchUsersOutput, failure: Failure | None = None) -> Case[SearchUsersOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_users_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def search_users_invalid_response(value: SearchUsersOutput, failure: Failure | None = None) -> Case[SearchUsersOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_users_invalid_response, '__module__', "dex_connectors.zendesk_support.supportmock")

def search_users_defect(value: SearchUsersOutput, failure: Failure | None = None) -> Case[SearchUsersOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_users_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def search_users_retry(failure: Failure, after_seconds: float = 0) -> Case[SearchUsersOutput]:
    return Case.retry(failure, after_seconds)

setattr(search_users_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def search_users_searched_default() -> Case[SearchUsersOutput]:
    return Case.branch_result(SEARCHED, SearchUsersOutput(users=(User(id=7701, name='Jane Smith', email='jane@acme.example.com', role='end-user'),), next_page=0))

setattr(search_users_searched_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_user_created(value: CreateUserOutput, failure: Failure | None = None) -> Case[CreateUserOutput]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_user_created, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_user_provider_rejected(value: CreateUserOutput, failure: Failure | None = None) -> Case[CreateUserOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_user_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_user_defect(value: CreateUserOutput, failure: Failure | None = None) -> Case[CreateUserOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_user_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_user_uncertain(value: CreateUserOutput, failure: Failure) -> Case[CreateUserOutput]:
    return Case.uncertain(value, failure)

setattr(create_user_uncertain, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_user_retry(failure: Failure, after_seconds: float = 0) -> Case[CreateUserOutput]:
    return Case.retry(failure, after_seconds)

setattr(create_user_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_user_created_default() -> Case[CreateUserOutput]:
    return Case.branch_result(CREATED, CreateUserOutput(user=User(id=7701, name='Jane Smith', email='jane@acme.example.com', external_id='dex-jane-1', role='end-user')))

setattr(create_user_created_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_user_updated(value: UpdateUserOutput, failure: Failure | None = None) -> Case[UpdateUserOutput]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_user_updated, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_user_not_found(value: UpdateUserOutput, failure: Failure | None = None) -> Case[UpdateUserOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_user_not_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_user_provider_rejected(value: UpdateUserOutput, failure: Failure | None = None) -> Case[UpdateUserOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_user_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_user_defect(value: UpdateUserOutput, failure: Failure | None = None) -> Case[UpdateUserOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_user_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_user_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdateUserOutput]:
    return Case.retry(failure, after_seconds)

setattr(update_user_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_user_updated_default() -> Case[UpdateUserOutput]:
    return Case.branch_result(UPDATED, UpdateUserOutput(user=User(id=7701, name='Jane Smith', email='jane@acme.example.com', role='end-user')))

setattr(update_user_updated_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_user_deleted(value: DeleteUserOutput, failure: Failure | None = None) -> Case[DeleteUserOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_user_deleted, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_user_not_found(value: DeleteUserOutput, failure: Failure | None = None) -> Case[DeleteUserOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_user_not_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_user_provider_rejected(value: DeleteUserOutput, failure: Failure | None = None) -> Case[DeleteUserOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_user_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_user_defect(value: DeleteUserOutput, failure: Failure | None = None) -> Case[DeleteUserOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_user_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_user_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteUserOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_user_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_user_deleted_default() -> Case[DeleteUserOutput]:
    return Case.branch_result(DELETED, DeleteUserOutput(user_id=7701))

setattr(delete_user_deleted_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_organizations_listed(value: ListOrganizationsOutput, failure: Failure | None = None) -> Case[ListOrganizationsOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_organizations_listed, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_organizations_provider_rejected(value: ListOrganizationsOutput, failure: Failure | None = None) -> Case[ListOrganizationsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_organizations_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_organizations_invalid_response(value: ListOrganizationsOutput, failure: Failure | None = None) -> Case[ListOrganizationsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_organizations_invalid_response, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_organizations_defect(value: ListOrganizationsOutput, failure: Failure | None = None) -> Case[ListOrganizationsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_organizations_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_organizations_retry(failure: Failure, after_seconds: float = 0) -> Case[ListOrganizationsOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_organizations_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_organizations_listed_default() -> Case[ListOrganizationsOutput]:
    return Case.paged(LISTED, (ListOrganizationsOutput(organizations=(Organization(id=1201, name='Acme', external_id='acme-1'),), next_cursor='cursor-1'), ListOrganizationsOutput(organizations=(Organization(id=1202, name='Northwind', external_id='northwind-1'),), next_cursor='cursor-2'), ListOrganizationsOutput(organizations=(), next_cursor='')))

setattr(list_organizations_listed_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def count_organizations_counted(value: CountOrganizationsOutput, failure: Failure | None = None) -> Case[CountOrganizationsOutput]:
    return Case.branch_result(COUNTED, value, failure)

setattr(count_organizations_counted, '__module__', "dex_connectors.zendesk_support.supportmock")

def count_organizations_provider_rejected(value: CountOrganizationsOutput, failure: Failure | None = None) -> Case[CountOrganizationsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(count_organizations_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def count_organizations_invalid_response(value: CountOrganizationsOutput, failure: Failure | None = None) -> Case[CountOrganizationsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(count_organizations_invalid_response, '__module__', "dex_connectors.zendesk_support.supportmock")

def count_organizations_defect(value: CountOrganizationsOutput, failure: Failure | None = None) -> Case[CountOrganizationsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(count_organizations_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def count_organizations_retry(failure: Failure, after_seconds: float = 0) -> Case[CountOrganizationsOutput]:
    return Case.retry(failure, after_seconds)

setattr(count_organizations_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def count_organizations_counted_default() -> Case[CountOrganizationsOutput]:
    return Case.branch_result(COUNTED, CountOrganizationsOutput(count=2))

setattr(count_organizations_counted_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_organization_found(value: GetOrganizationOutput, failure: Failure | None = None) -> Case[GetOrganizationOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_organization_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_organization_not_found(value: GetOrganizationOutput, failure: Failure | None = None) -> Case[GetOrganizationOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_organization_not_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_organization_provider_rejected(value: GetOrganizationOutput, failure: Failure | None = None) -> Case[GetOrganizationOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_organization_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_organization_invalid_response(value: GetOrganizationOutput, failure: Failure | None = None) -> Case[GetOrganizationOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_organization_invalid_response, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_organization_defect(value: GetOrganizationOutput, failure: Failure | None = None) -> Case[GetOrganizationOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_organization_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_organization_retry(failure: Failure, after_seconds: float = 0) -> Case[GetOrganizationOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_organization_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_organization_found_default() -> Case[GetOrganizationOutput]:
    return Case.branch_result(FOUND, GetOrganizationOutput(organization=Organization(id=1201, name='Acme', external_id='acme-1')))

setattr(get_organization_found_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_organization_related_found(value: GetOrganizationRelatedOutput, failure: Failure | None = None) -> Case[GetOrganizationRelatedOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_organization_related_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_organization_related_not_found(value: GetOrganizationRelatedOutput, failure: Failure | None = None) -> Case[GetOrganizationRelatedOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_organization_related_not_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_organization_related_provider_rejected(value: GetOrganizationRelatedOutput, failure: Failure | None = None) -> Case[GetOrganizationRelatedOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_organization_related_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_organization_related_invalid_response(value: GetOrganizationRelatedOutput, failure: Failure | None = None) -> Case[GetOrganizationRelatedOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_organization_related_invalid_response, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_organization_related_defect(value: GetOrganizationRelatedOutput, failure: Failure | None = None) -> Case[GetOrganizationRelatedOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_organization_related_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_organization_related_retry(failure: Failure, after_seconds: float = 0) -> Case[GetOrganizationRelatedOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_organization_related_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_organization_related_found_default() -> Case[GetOrganizationRelatedOutput]:
    return Case.branch_result(FOUND, GetOrganizationRelatedOutput(tickets_count=12, users_count=4))

setattr(get_organization_related_found_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_user_organizations_listed(value: ListUserOrganizationsOutput, failure: Failure | None = None) -> Case[ListUserOrganizationsOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_user_organizations_listed, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_user_organizations_not_found(value: ListUserOrganizationsOutput, failure: Failure | None = None) -> Case[ListUserOrganizationsOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_user_organizations_not_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_user_organizations_provider_rejected(value: ListUserOrganizationsOutput, failure: Failure | None = None) -> Case[ListUserOrganizationsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_user_organizations_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_user_organizations_invalid_response(value: ListUserOrganizationsOutput, failure: Failure | None = None) -> Case[ListUserOrganizationsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_user_organizations_invalid_response, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_user_organizations_defect(value: ListUserOrganizationsOutput, failure: Failure | None = None) -> Case[ListUserOrganizationsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_user_organizations_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_user_organizations_retry(failure: Failure, after_seconds: float = 0) -> Case[ListUserOrganizationsOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_user_organizations_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def list_user_organizations_listed_default() -> Case[ListUserOrganizationsOutput]:
    return Case.paged(LISTED, (ListUserOrganizationsOutput(organizations=(Organization(id=1201, name='Acme', external_id='acme-1'),), next_cursor='cursor-1'), ListUserOrganizationsOutput(organizations=(Organization(id=1202, name='Northwind', external_id='northwind-1'),), next_cursor='cursor-2'), ListUserOrganizationsOutput(organizations=(), next_cursor='')))

setattr(list_user_organizations_listed_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_user_related_found(value: GetUserRelatedOutput, failure: Failure | None = None) -> Case[GetUserRelatedOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_user_related_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_user_related_not_found(value: GetUserRelatedOutput, failure: Failure | None = None) -> Case[GetUserRelatedOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_user_related_not_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_user_related_provider_rejected(value: GetUserRelatedOutput, failure: Failure | None = None) -> Case[GetUserRelatedOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_user_related_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_user_related_invalid_response(value: GetUserRelatedOutput, failure: Failure | None = None) -> Case[GetUserRelatedOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_user_related_invalid_response, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_user_related_defect(value: GetUserRelatedOutput, failure: Failure | None = None) -> Case[GetUserRelatedOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_user_related_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_user_related_retry(failure: Failure, after_seconds: float = 0) -> Case[GetUserRelatedOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_user_related_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_user_related_found_default() -> Case[GetUserRelatedOutput]:
    return Case.branch_result(FOUND, GetUserRelatedOutput(assigned_tickets=5, requested_tickets=10, ccd_tickets=3, organization_subscriptions=1))

setattr(get_user_related_found_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_organization_created(value: CreateOrganizationOutput, failure: Failure | None = None) -> Case[CreateOrganizationOutput]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_organization_created, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_organization_provider_rejected(value: CreateOrganizationOutput, failure: Failure | None = None) -> Case[CreateOrganizationOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_organization_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_organization_defect(value: CreateOrganizationOutput, failure: Failure | None = None) -> Case[CreateOrganizationOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_organization_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_organization_uncertain(value: CreateOrganizationOutput, failure: Failure) -> Case[CreateOrganizationOutput]:
    return Case.uncertain(value, failure)

setattr(create_organization_uncertain, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_organization_retry(failure: Failure, after_seconds: float = 0) -> Case[CreateOrganizationOutput]:
    return Case.retry(failure, after_seconds)

setattr(create_organization_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_organization_created_default() -> Case[CreateOrganizationOutput]:
    return Case.branch_result(CREATED, CreateOrganizationOutput(organization=Organization(id=1201, name='Acme', external_id='acme-1')))

setattr(create_organization_created_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_organization_updated(value: UpdateOrganizationOutput, failure: Failure | None = None) -> Case[UpdateOrganizationOutput]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_organization_updated, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_organization_not_found(value: UpdateOrganizationOutput, failure: Failure | None = None) -> Case[UpdateOrganizationOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_organization_not_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_organization_provider_rejected(value: UpdateOrganizationOutput, failure: Failure | None = None) -> Case[UpdateOrganizationOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_organization_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_organization_defect(value: UpdateOrganizationOutput, failure: Failure | None = None) -> Case[UpdateOrganizationOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_organization_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_organization_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdateOrganizationOutput]:
    return Case.retry(failure, after_seconds)

setattr(update_organization_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_organization_updated_default() -> Case[UpdateOrganizationOutput]:
    return Case.branch_result(UPDATED, UpdateOrganizationOutput(organization=Organization(id=1201, name='Acme', external_id='acme-1')))

setattr(update_organization_updated_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_organization_deleted(value: DeleteOrganizationOutput, failure: Failure | None = None) -> Case[DeleteOrganizationOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_organization_deleted, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_organization_not_found(value: DeleteOrganizationOutput, failure: Failure | None = None) -> Case[DeleteOrganizationOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_organization_not_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_organization_provider_rejected(value: DeleteOrganizationOutput, failure: Failure | None = None) -> Case[DeleteOrganizationOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_organization_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_organization_defect(value: DeleteOrganizationOutput, failure: Failure | None = None) -> Case[DeleteOrganizationOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_organization_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_organization_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteOrganizationOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_organization_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def delete_organization_deleted_default() -> Case[DeleteOrganizationOutput]:
    return Case.branch_result(DELETED, DeleteOrganizationOutput(organization_id=1201))

setattr(delete_organization_deleted_default, '__module__', "dex_connectors.zendesk_support.supportmock")

def search_tickets_searched(value: SearchTicketsOutput, failure: Failure | None = None) -> Case[SearchTicketsOutput]:
    return Case.branch_result(SEARCHED, value, failure)

setattr(search_tickets_searched, '__module__', "dex_connectors.zendesk_support.supportmock")

def search_tickets_provider_rejected(value: SearchTicketsOutput, failure: Failure | None = None) -> Case[SearchTicketsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_tickets_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def search_tickets_invalid_response(value: SearchTicketsOutput, failure: Failure | None = None) -> Case[SearchTicketsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_tickets_invalid_response, '__module__', "dex_connectors.zendesk_support.supportmock")

def search_tickets_defect(value: SearchTicketsOutput, failure: Failure | None = None) -> Case[SearchTicketsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_tickets_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def search_tickets_retry(failure: Failure, after_seconds: float = 0) -> Case[SearchTicketsOutput]:
    return Case.retry(failure, after_seconds)

setattr(search_tickets_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def search_tickets_customer_issue_tickets() -> Case[SearchTicketsOutput]:
    return Case.paged(SEARCHED, (SearchTicketsOutput(tickets=(Ticket(id=35435, agent_url='https://acme.zendesk.com/agent/tickets/35435', subject='Double charge on order 88213', status='pending', requester_id=7701, tags=('billing-double-charge',), created_at=datetime.fromisoformat("2026-10-20T08:00:00Z".replace('Z', '+00:00')), updated_at=datetime.fromisoformat("2026-10-21T08:00:00Z".replace('Z', '+00:00'))), Ticket(id=35436, agent_url='https://acme.zendesk.com/agent/tickets/35436', subject='Double charge on order 88213', status='pending', requester_id=7701, tags=('billing-double-charge',), created_at=datetime.fromisoformat("2026-10-21T08:00:00Z".replace('Z', '+00:00')), updated_at=datetime.fromisoformat("2026-10-22T08:00:00Z".replace('Z', '+00:00')))), next_cursor='cursor-1'), SearchTicketsOutput(tickets=(Ticket(id=35438, agent_url='https://acme.zendesk.com/agent/tickets/35438', subject='Double charge on order 88213', status='solved', requester_id=7701, tags=('billing-double-charge',), created_at=datetime.fromisoformat("2026-10-22T09:00:00Z".replace('Z', '+00:00')), updated_at=datetime.fromisoformat("2026-10-23T09:00:00Z".replace('Z', '+00:00'))),), next_cursor='cursor-2'), SearchTicketsOutput(tickets=(), next_cursor='')))

setattr(search_tickets_customer_issue_tickets, '__module__', "dex_connectors.zendesk_support.supportmock")

def search_tickets_access_denied() -> Case[SearchTicketsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, SearchTicketsOutput(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "searchTickets", "Zendesk rejected the request with HTTP 403."))

setattr(search_tickets_access_denied, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_ticket_found(value: TicketDetails, failure: Failure | None = None) -> Case[TicketDetails]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_ticket_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_ticket_not_found(value: TicketDetails, failure: Failure | None = None) -> Case[TicketDetails]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_ticket_not_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_ticket_provider_rejected(value: TicketDetails, failure: Failure | None = None) -> Case[TicketDetails]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_ticket_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_ticket_invalid_response(value: TicketDetails, failure: Failure | None = None) -> Case[TicketDetails]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_ticket_invalid_response, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_ticket_defect(value: TicketDetails, failure: Failure | None = None) -> Case[TicketDetails]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_ticket_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_ticket_retry(failure: Failure, after_seconds: float = 0) -> Case[TicketDetails]:
    return Case.retry(failure, after_seconds)

setattr(get_ticket_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_ticket_customer_issue_ticket() -> Case[TicketDetails]:
    return Case.branch_result(FOUND, TicketDetails(ticket=Ticket(id=35436, agent_url='https://acme.zendesk.com/agent/tickets/35436', subject='Double charge on order 88213', status='pending', requester_id=7701, tags=('billing-double-charge',), created_at=datetime.fromisoformat("2026-10-21T08:00:00Z".replace('Z', '+00:00')), updated_at=datetime.fromisoformat("2026-10-22T08:00:00Z".replace('Z', '+00:00'))), requester=TicketUser(id=7701, name='Jane Smith', email='jane@acme.example.com', role='end-user'), latest_comments=(TicketComment(id=88001, author_id=7701, is_public=True, body='I was charged twice for order 88213.', created_at=datetime.fromisoformat("2026-10-21T08:00:00Z".replace('Z', '+00:00'))),)))

setattr(get_ticket_customer_issue_ticket, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_ticket_missing_ticket() -> Case[TicketDetails]:
    return Case.branch_result(NOT_FOUND, TicketDetails(ticket=Ticket(status='')), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "getTicket", "Zendesk found no such resource."))

setattr(get_ticket_missing_ticket, '__module__', "dex_connectors.zendesk_support.supportmock")

def get_ticket_access_denied() -> Case[TicketDetails]:
    return Case.branch_result(PROVIDER_REJECTED, TicketDetails(ticket=Ticket(status='')), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "getTicket", "Zendesk rejected the request with HTTP 403."))

setattr(get_ticket_access_denied, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_ticket_created(value: CreateTicketOutput, failure: Failure | None = None) -> Case[CreateTicketOutput]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_ticket_created, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_ticket_provider_rejected(value: CreateTicketOutput, failure: Failure | None = None) -> Case[CreateTicketOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_ticket_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_ticket_invalid_response(value: CreateTicketOutput, failure: Failure | None = None) -> Case[CreateTicketOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_ticket_invalid_response, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_ticket_defect(value: CreateTicketOutput, failure: Failure | None = None) -> Case[CreateTicketOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_ticket_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_ticket_retry(failure: Failure, after_seconds: float = 0) -> Case[CreateTicketOutput]:
    return Case.retry(failure, after_seconds)

setattr(create_ticket_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_ticket_opened_customer_issue() -> Case[CreateTicketOutput]:
    return Case.branch_result(CREATED, CreateTicketOutput(ticket=Ticket(id=35437, agent_url='https://acme.zendesk.com/agent/tickets/35437', subject='Double charge on order 88213', description='I was charged twice for order 88213.', status='open', priority='normal', requester_id=7701, tags=('billing-double-charge',), created_at=datetime.fromisoformat("2026-10-26T12:00:00Z".replace('Z', '+00:00')), updated_at=datetime.fromisoformat("2026-10-26T12:00:00Z".replace('Z', '+00:00')))))

setattr(create_ticket_opened_customer_issue, '__module__', "dex_connectors.zendesk_support.supportmock")

def create_ticket_access_denied() -> Case[CreateTicketOutput]:
    return Case.branch_result(PROVIDER_REJECTED, CreateTicketOutput(ticket=Ticket(status='')), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "createTicket", "Zendesk rejected the request with HTTP 403."))

setattr(create_ticket_access_denied, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_ticket_updated(value: UpdateTicketOutput, failure: Failure | None = None) -> Case[UpdateTicketOutput]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_ticket_updated, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_ticket_not_found(value: UpdateTicketOutput, failure: Failure | None = None) -> Case[UpdateTicketOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_ticket_not_found, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_ticket_conflict(value: UpdateTicketOutput, failure: Failure | None = None) -> Case[UpdateTicketOutput]:
    return Case.branch_result(CONFLICT, value, failure)

setattr(update_ticket_conflict, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_ticket_provider_rejected(value: UpdateTicketOutput, failure: Failure | None = None) -> Case[UpdateTicketOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_ticket_provider_rejected, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_ticket_invalid_response(value: UpdateTicketOutput, failure: Failure | None = None) -> Case[UpdateTicketOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_ticket_invalid_response, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_ticket_uncertain(value: UpdateTicketOutput, failure: Failure) -> Case[UpdateTicketOutput]:
    return Case.uncertain(value, failure)

setattr(update_ticket_uncertain, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_ticket_defect(value: UpdateTicketOutput, failure: Failure | None = None) -> Case[UpdateTicketOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_ticket_defect, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_ticket_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdateTicketOutput]:
    return Case.retry(failure, after_seconds)

setattr(update_ticket_retry, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_ticket_followed_up_customer_issue() -> Case[UpdateTicketOutput]:
    return Case.branch_result(UPDATED, UpdateTicketOutput(ticket=Ticket(id=35436, agent_url='https://acme.zendesk.com/agent/tickets/35436', subject='Double charge on order 88213', status='open', requester_id=7701, tags=('billing-double-charge', 'dex-repeat-contact'), created_at=datetime.fromisoformat("2026-10-21T08:00:00Z".replace('Z', '+00:00')), updated_at=datetime.fromisoformat("2026-10-26T12:00:00Z".replace('Z', '+00:00'))), was_already_applied=False))

setattr(update_ticket_followed_up_customer_issue, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_ticket_missing_ticket() -> Case[UpdateTicketOutput]:
    return Case.branch_result(NOT_FOUND, UpdateTicketOutput(ticket=Ticket(status='')), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "updateTicket", "Zendesk found no such resource."))

setattr(update_ticket_missing_ticket, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_ticket_ticket_changed() -> Case[UpdateTicketOutput]:
    return Case.branch_result(CONFLICT, UpdateTicketOutput(ticket=Ticket(id=35436, agent_url='https://acme.zendesk.com/agent/tickets/35436', subject='Double charge on order 88213', status='pending', requester_id=7701, tags=('billing-double-charge',), created_at=datetime.fromisoformat("2026-10-21T08:00:00Z".replace('Z', '+00:00')), updated_at=datetime.fromisoformat("2026-10-22T08:00:00Z".replace('Z', '+00:00')))), Failure(FailureKind.CONFLICT, CONNECTOR_ID, "updateTicket", "The ticket changed after expectedUpdatedAt."))

setattr(update_ticket_ticket_changed, '__module__', "dex_connectors.zendesk_support.supportmock")

def update_ticket_access_denied() -> Case[UpdateTicketOutput]:
    return Case.branch_result(PROVIDER_REJECTED, UpdateTicketOutput(ticket=Ticket(status='')), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "updateTicket", "Zendesk rejected the request with HTTP 403."))

setattr(update_ticket_access_denied, '__module__', "dex_connectors.zendesk_support.supportmock")


class Mock:

    def __init__(self, connection_name: str = "zendesk-support") -> None:
        self.list_tickets_script: Query[ListTicketsInput, ListTicketsOutput] = Query(LIST_TICKETS_DEFINITION)
        self.list_tickets_script.default(list_tickets_listed_default())
        self.delete_ticket_script: Mutation[DeleteTicketInput, DeleteTicketOutput] = Mutation(DELETE_TICKET_DEFINITION)
        self.delete_ticket_script.default(delete_ticket_deleted_default())
        self.recover_suspended_ticket_script: Mutation[RecoverSuspendedTicketInput, RecoverSuspendedTicketOutput] = Mutation(RECOVER_SUSPENDED_TICKET_DEFINITION)
        self.recover_suspended_ticket_script.default(recover_suspended_ticket_recovered_default())
        self.list_ticket_fields_script: Query[ListTicketFieldsInput, ListTicketFieldsOutput] = Query(LIST_TICKET_FIELDS_DEFINITION)
        self.list_ticket_fields_script.default(list_ticket_fields_listed_default())
        self.get_ticket_field_script: Query[GetTicketFieldInput, GetTicketFieldOutput] = Query(GET_TICKET_FIELD_DEFINITION)
        self.get_ticket_field_script.default(get_ticket_field_found_default())
        self.list_users_script: Query[ListUsersInput, ListUsersOutput] = Query(LIST_USERS_DEFINITION)
        self.list_users_script.default(list_users_listed_default())
        self.get_user_script: Query[GetUserInput, GetUserOutput] = Query(GET_USER_DEFINITION)
        self.get_user_script.default(get_user_found_default())
        self.search_users_script: Query[SearchUsersInput, SearchUsersOutput] = Query(SEARCH_USERS_DEFINITION)
        self.search_users_script.default(search_users_searched_default())
        self.create_user_script: Mutation[CreateUserInput, CreateUserOutput] = Mutation(CREATE_USER_DEFINITION)
        self.create_user_script.default(create_user_created_default())
        self.update_user_script: Mutation[UpdateUserInput, UpdateUserOutput] = Mutation(UPDATE_USER_DEFINITION)
        self.update_user_script.default(update_user_updated_default())
        self.delete_user_script: Mutation[DeleteUserInput, DeleteUserOutput] = Mutation(DELETE_USER_DEFINITION)
        self.delete_user_script.default(delete_user_deleted_default())
        self.list_organizations_script: Query[ListOrganizationsInput, ListOrganizationsOutput] = Query(LIST_ORGANIZATIONS_DEFINITION)
        self.list_organizations_script.default(list_organizations_listed_default())
        self.count_organizations_script: Query[CountOrganizationsInput, CountOrganizationsOutput] = Query(COUNT_ORGANIZATIONS_DEFINITION)
        self.count_organizations_script.default(count_organizations_counted_default())
        self.get_organization_script: Query[GetOrganizationInput, GetOrganizationOutput] = Query(GET_ORGANIZATION_DEFINITION)
        self.get_organization_script.default(get_organization_found_default())
        self.get_organization_related_script: Query[GetOrganizationRelatedInput, GetOrganizationRelatedOutput] = Query(GET_ORGANIZATION_RELATED_DEFINITION)
        self.get_organization_related_script.default(get_organization_related_found_default())
        self.list_user_organizations_script: Query[ListUserOrganizationsInput, ListUserOrganizationsOutput] = Query(LIST_USER_ORGANIZATIONS_DEFINITION)
        self.list_user_organizations_script.default(list_user_organizations_listed_default())
        self.get_user_related_script: Query[GetUserRelatedInput, GetUserRelatedOutput] = Query(GET_USER_RELATED_DEFINITION)
        self.get_user_related_script.default(get_user_related_found_default())
        self.create_organization_script: Mutation[CreateOrganizationInput, CreateOrganizationOutput] = Mutation(CREATE_ORGANIZATION_DEFINITION)
        self.create_organization_script.default(create_organization_created_default())
        self.update_organization_script: Mutation[UpdateOrganizationInput, UpdateOrganizationOutput] = Mutation(UPDATE_ORGANIZATION_DEFINITION)
        self.update_organization_script.default(update_organization_updated_default())
        self.delete_organization_script: Mutation[DeleteOrganizationInput, DeleteOrganizationOutput] = Mutation(DELETE_ORGANIZATION_DEFINITION)
        self.delete_organization_script.default(delete_organization_deleted_default())
        self.search_tickets_script: Query[SearchTicketsInput, SearchTicketsOutput] = Query(SEARCH_TICKETS_DEFINITION)
        self.search_tickets_script.default(search_tickets_customer_issue_tickets())
        self.get_ticket_script: Query[GetTicketInput, TicketDetails] = Query(GET_TICKET_DEFINITION)
        self.get_ticket_script.default(get_ticket_customer_issue_ticket())
        self.create_ticket_script: Mutation[CreateTicketInput, CreateTicketOutput] = Mutation(CREATE_TICKET_DEFINITION)
        self.create_ticket_script.default(create_ticket_opened_customer_issue())
        self.update_ticket_script: Mutation[UpdateTicketInput, UpdateTicketOutput] = Mutation(UPDATE_TICKET_DEFINITION)
        self.update_ticket_script.default(update_ticket_followed_up_customer_issue())
        self._connection = new_connection_with_operations(
            list_tickets=self.list_tickets_script,
            delete_ticket=self.delete_ticket_script,
            recover_suspended_ticket=self.recover_suspended_ticket_script,
            list_ticket_fields=self.list_ticket_fields_script,
            get_ticket_field=self.get_ticket_field_script,
            list_users=self.list_users_script,
            get_user=self.get_user_script,
            search_users=self.search_users_script,
            create_user=self.create_user_script,
            update_user=self.update_user_script,
            delete_user=self.delete_user_script,
            list_organizations=self.list_organizations_script,
            count_organizations=self.count_organizations_script,
            get_organization=self.get_organization_script,
            get_organization_related=self.get_organization_related_script,
            list_user_organizations=self.list_user_organizations_script,
            get_user_related=self.get_user_related_script,
            create_organization=self.create_organization_script,
            update_organization=self.update_organization_script,
            delete_organization=self.delete_organization_script,
            search_tickets=self.search_tickets_script,
            get_ticket=self.get_ticket_script,
            create_ticket=self.create_ticket_script,
            update_ticket=self.update_ticket_script,
            reference=ConnectionRef(PROVIDER, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.zendesk_support.supportmock")

__all__ = [
    "Mock",
    "list_tickets_listed",
    "list_tickets_provider_rejected",
    "list_tickets_invalid_response",
    "list_tickets_defect",
    "list_tickets_retry",
    "list_tickets_listed_default",
    "delete_ticket_deleted",
    "delete_ticket_not_found",
    "delete_ticket_provider_rejected",
    "delete_ticket_defect",
    "delete_ticket_retry",
    "delete_ticket_deleted_default",
    "recover_suspended_ticket_recovered",
    "recover_suspended_ticket_not_found",
    "recover_suspended_ticket_provider_rejected",
    "recover_suspended_ticket_defect",
    "recover_suspended_ticket_uncertain",
    "recover_suspended_ticket_retry",
    "recover_suspended_ticket_recovered_default",
    "list_ticket_fields_listed",
    "list_ticket_fields_provider_rejected",
    "list_ticket_fields_invalid_response",
    "list_ticket_fields_defect",
    "list_ticket_fields_retry",
    "list_ticket_fields_listed_default",
    "get_ticket_field_found",
    "get_ticket_field_not_found",
    "get_ticket_field_provider_rejected",
    "get_ticket_field_invalid_response",
    "get_ticket_field_defect",
    "get_ticket_field_retry",
    "get_ticket_field_found_default",
    "list_users_listed",
    "list_users_provider_rejected",
    "list_users_invalid_response",
    "list_users_defect",
    "list_users_retry",
    "list_users_listed_default",
    "get_user_found",
    "get_user_not_found",
    "get_user_provider_rejected",
    "get_user_invalid_response",
    "get_user_defect",
    "get_user_retry",
    "get_user_found_default",
    "search_users_searched",
    "search_users_provider_rejected",
    "search_users_invalid_response",
    "search_users_defect",
    "search_users_retry",
    "search_users_searched_default",
    "create_user_created",
    "create_user_provider_rejected",
    "create_user_defect",
    "create_user_uncertain",
    "create_user_retry",
    "create_user_created_default",
    "update_user_updated",
    "update_user_not_found",
    "update_user_provider_rejected",
    "update_user_defect",
    "update_user_retry",
    "update_user_updated_default",
    "delete_user_deleted",
    "delete_user_not_found",
    "delete_user_provider_rejected",
    "delete_user_defect",
    "delete_user_retry",
    "delete_user_deleted_default",
    "list_organizations_listed",
    "list_organizations_provider_rejected",
    "list_organizations_invalid_response",
    "list_organizations_defect",
    "list_organizations_retry",
    "list_organizations_listed_default",
    "count_organizations_counted",
    "count_organizations_provider_rejected",
    "count_organizations_invalid_response",
    "count_organizations_defect",
    "count_organizations_retry",
    "count_organizations_counted_default",
    "get_organization_found",
    "get_organization_not_found",
    "get_organization_provider_rejected",
    "get_organization_invalid_response",
    "get_organization_defect",
    "get_organization_retry",
    "get_organization_found_default",
    "get_organization_related_found",
    "get_organization_related_not_found",
    "get_organization_related_provider_rejected",
    "get_organization_related_invalid_response",
    "get_organization_related_defect",
    "get_organization_related_retry",
    "get_organization_related_found_default",
    "list_user_organizations_listed",
    "list_user_organizations_not_found",
    "list_user_organizations_provider_rejected",
    "list_user_organizations_invalid_response",
    "list_user_organizations_defect",
    "list_user_organizations_retry",
    "list_user_organizations_listed_default",
    "get_user_related_found",
    "get_user_related_not_found",
    "get_user_related_provider_rejected",
    "get_user_related_invalid_response",
    "get_user_related_defect",
    "get_user_related_retry",
    "get_user_related_found_default",
    "create_organization_created",
    "create_organization_provider_rejected",
    "create_organization_defect",
    "create_organization_uncertain",
    "create_organization_retry",
    "create_organization_created_default",
    "update_organization_updated",
    "update_organization_not_found",
    "update_organization_provider_rejected",
    "update_organization_defect",
    "update_organization_retry",
    "update_organization_updated_default",
    "delete_organization_deleted",
    "delete_organization_not_found",
    "delete_organization_provider_rejected",
    "delete_organization_defect",
    "delete_organization_retry",
    "delete_organization_deleted_default",
    "search_tickets_searched",
    "search_tickets_provider_rejected",
    "search_tickets_invalid_response",
    "search_tickets_defect",
    "search_tickets_retry",
    "search_tickets_customer_issue_tickets",
    "search_tickets_access_denied",
    "get_ticket_found",
    "get_ticket_not_found",
    "get_ticket_provider_rejected",
    "get_ticket_invalid_response",
    "get_ticket_defect",
    "get_ticket_retry",
    "get_ticket_customer_issue_ticket",
    "get_ticket_missing_ticket",
    "get_ticket_access_denied",
    "create_ticket_created",
    "create_ticket_provider_rejected",
    "create_ticket_invalid_response",
    "create_ticket_defect",
    "create_ticket_retry",
    "create_ticket_opened_customer_issue",
    "create_ticket_access_denied",
    "update_ticket_updated",
    "update_ticket_not_found",
    "update_ticket_conflict",
    "update_ticket_provider_rejected",
    "update_ticket_invalid_response",
    "update_ticket_uncertain",
    "update_ticket_defect",
    "update_ticket_retry",
    "update_ticket_followed_up_customer_issue",
    "update_ticket_missing_ticket",
    "update_ticket_ticket_changed",
    "update_ticket_access_denied",
]
