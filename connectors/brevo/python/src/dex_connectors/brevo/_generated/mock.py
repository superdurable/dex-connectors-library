# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AttributeChangeResult, AttributeEnumerationValue, AttributeIdentity, AttributesList, Contact, ContactChangeResult, ContactIdentity, ContactWriteResult, ContactsList, CreateAttributeInput, CreateContactInput, CreateOrUpdateContactInput, CreateSenderInput, DeleteAttributeInput, DeleteContactInput, DeleteSenderInput, EmailSendResult, GetContactInput, ListAttributesInput, ListContactsInput, ListSendersInput, SendEmailInput, SendTemplateEmailInput, SenderChangeResult, SenderIdentity, SendersList, UpdateAttributeInput, UpdateContactInput, UpdateSenderInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_ATTRIBUTE_DEFINITION, CREATE_CONTACT_DEFINITION, CREATE_OR_UPDATE_CONTACT_DEFINITION, CREATE_SENDER_DEFINITION, DEFECT, DELETED, DELETE_ATTRIBUTE_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_SENDER_DEFINITION, FOUND, GET_CONTACT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ATTRIBUTES_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_SENDERS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, SAVED, SEND_EMAIL_DEFINITION, SEND_TEMPLATE_EMAIL_DEFINITION, SENT, UNCERTAIN, UPDATED, UPDATE_ATTRIBUTE_DEFINITION, UPDATE_CONTACT_DEFINITION, UPDATE_SENDER_DEFINITION

def create_contact_created(value: ContactWriteResult, failure: Failure | None = None) -> Case[ContactWriteResult]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_contact_created, '__module__', "dex_connectors.brevo.brevomock")

def create_contact_provider_rejected(value: ContactWriteResult, failure: Failure | None = None) -> Case[ContactWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_contact_provider_rejected, '__module__', "dex_connectors.brevo.brevomock")

def create_contact_defect(value: ContactWriteResult, failure: Failure | None = None) -> Case[ContactWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_contact_defect, '__module__', "dex_connectors.brevo.brevomock")

def create_contact_uncertain(value: ContactWriteResult, failure: Failure) -> Case[ContactWriteResult]:
    return Case.uncertain(value, failure)

setattr(create_contact_uncertain, '__module__', "dex_connectors.brevo.brevomock")

def create_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(create_contact_retry, '__module__', "dex_connectors.brevo.brevomock")

def create_contact_created_default() -> Case[ContactWriteResult]:
    return Case.branch_result(CREATED, ContactWriteResult(id=21, email='member@meridian.example', created=True))

setattr(create_contact_created_default, '__module__', "dex_connectors.brevo.brevomock")

def list_contacts_listed(value: ContactsList, failure: Failure | None = None) -> Case[ContactsList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contacts_listed, '__module__', "dex_connectors.brevo.brevomock")

def list_contacts_provider_rejected(value: ContactsList, failure: Failure | None = None) -> Case[ContactsList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contacts_provider_rejected, '__module__', "dex_connectors.brevo.brevomock")

def list_contacts_invalid_response(value: ContactsList, failure: Failure | None = None) -> Case[ContactsList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contacts_invalid_response, '__module__', "dex_connectors.brevo.brevomock")

def list_contacts_defect(value: ContactsList, failure: Failure | None = None) -> Case[ContactsList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contacts_defect, '__module__', "dex_connectors.brevo.brevomock")

def list_contacts_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactsList]:
    return Case.retry(failure, after_seconds)

setattr(list_contacts_retry, '__module__', "dex_connectors.brevo.brevomock")

def list_contacts_listed_default() -> Case[ContactsList]:
    return Case.branch_result(LISTED, ContactsList(contacts=(ContactIdentity(id=21, email='member@meridian.example'),), count=1))

setattr(list_contacts_listed_default, '__module__', "dex_connectors.brevo.brevomock")

def update_contact_updated(value: ContactChangeResult, failure: Failure | None = None) -> Case[ContactChangeResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_contact_updated, '__module__', "dex_connectors.brevo.brevomock")

def update_contact_not_found(value: ContactChangeResult, failure: Failure | None = None) -> Case[ContactChangeResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_contact_not_found, '__module__', "dex_connectors.brevo.brevomock")

def update_contact_provider_rejected(value: ContactChangeResult, failure: Failure | None = None) -> Case[ContactChangeResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_contact_provider_rejected, '__module__', "dex_connectors.brevo.brevomock")

def update_contact_defect(value: ContactChangeResult, failure: Failure | None = None) -> Case[ContactChangeResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_contact_defect, '__module__', "dex_connectors.brevo.brevomock")

def update_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactChangeResult]:
    return Case.retry(failure, after_seconds)

setattr(update_contact_retry, '__module__', "dex_connectors.brevo.brevomock")

def update_contact_updated_default() -> Case[ContactChangeResult]:
    return Case.branch_result(UPDATED, ContactChangeResult(email='member@meridian.example'))

setattr(update_contact_updated_default, '__module__', "dex_connectors.brevo.brevomock")

def delete_contact_deleted(value: ContactChangeResult, failure: Failure | None = None) -> Case[ContactChangeResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_contact_deleted, '__module__', "dex_connectors.brevo.brevomock")

def delete_contact_not_found(value: ContactChangeResult, failure: Failure | None = None) -> Case[ContactChangeResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_contact_not_found, '__module__', "dex_connectors.brevo.brevomock")

def delete_contact_provider_rejected(value: ContactChangeResult, failure: Failure | None = None) -> Case[ContactChangeResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_contact_provider_rejected, '__module__', "dex_connectors.brevo.brevomock")

def delete_contact_defect(value: ContactChangeResult, failure: Failure | None = None) -> Case[ContactChangeResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_contact_defect, '__module__', "dex_connectors.brevo.brevomock")

def delete_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactChangeResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_contact_retry, '__module__', "dex_connectors.brevo.brevomock")

def delete_contact_deleted_default() -> Case[ContactChangeResult]:
    return Case.branch_result(DELETED, ContactChangeResult(email='member@meridian.example'))

setattr(delete_contact_deleted_default, '__module__', "dex_connectors.brevo.brevomock")

def list_attributes_listed(value: AttributesList, failure: Failure | None = None) -> Case[AttributesList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_attributes_listed, '__module__', "dex_connectors.brevo.brevomock")

def list_attributes_provider_rejected(value: AttributesList, failure: Failure | None = None) -> Case[AttributesList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_attributes_provider_rejected, '__module__', "dex_connectors.brevo.brevomock")

def list_attributes_invalid_response(value: AttributesList, failure: Failure | None = None) -> Case[AttributesList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_attributes_invalid_response, '__module__', "dex_connectors.brevo.brevomock")

def list_attributes_defect(value: AttributesList, failure: Failure | None = None) -> Case[AttributesList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_attributes_defect, '__module__', "dex_connectors.brevo.brevomock")

def list_attributes_retry(failure: Failure, after_seconds: float = 0) -> Case[AttributesList]:
    return Case.retry(failure, after_seconds)

setattr(list_attributes_retry, '__module__', "dex_connectors.brevo.brevomock")

def list_attributes_listed_default() -> Case[AttributesList]:
    return Case.branch_result(LISTED, AttributesList(attributes=(AttributeIdentity(name='FIRSTNAME', category='normal', type='text'),)))

setattr(list_attributes_listed_default, '__module__', "dex_connectors.brevo.brevomock")

def create_attribute_created(value: AttributeChangeResult, failure: Failure | None = None) -> Case[AttributeChangeResult]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_attribute_created, '__module__', "dex_connectors.brevo.brevomock")

def create_attribute_provider_rejected(value: AttributeChangeResult, failure: Failure | None = None) -> Case[AttributeChangeResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_attribute_provider_rejected, '__module__', "dex_connectors.brevo.brevomock")

def create_attribute_defect(value: AttributeChangeResult, failure: Failure | None = None) -> Case[AttributeChangeResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_attribute_defect, '__module__', "dex_connectors.brevo.brevomock")

def create_attribute_uncertain(value: AttributeChangeResult, failure: Failure) -> Case[AttributeChangeResult]:
    return Case.uncertain(value, failure)

setattr(create_attribute_uncertain, '__module__', "dex_connectors.brevo.brevomock")

def create_attribute_retry(failure: Failure, after_seconds: float = 0) -> Case[AttributeChangeResult]:
    return Case.retry(failure, after_seconds)

setattr(create_attribute_retry, '__module__', "dex_connectors.brevo.brevomock")

def create_attribute_created_default() -> Case[AttributeChangeResult]:
    return Case.branch_result(CREATED, AttributeChangeResult(category='normal', name='CUSTOMER_CODE'))

setattr(create_attribute_created_default, '__module__', "dex_connectors.brevo.brevomock")

def update_attribute_updated(value: AttributeChangeResult, failure: Failure | None = None) -> Case[AttributeChangeResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_attribute_updated, '__module__', "dex_connectors.brevo.brevomock")

def update_attribute_not_found(value: AttributeChangeResult, failure: Failure | None = None) -> Case[AttributeChangeResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_attribute_not_found, '__module__', "dex_connectors.brevo.brevomock")

def update_attribute_provider_rejected(value: AttributeChangeResult, failure: Failure | None = None) -> Case[AttributeChangeResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_attribute_provider_rejected, '__module__', "dex_connectors.brevo.brevomock")

def update_attribute_defect(value: AttributeChangeResult, failure: Failure | None = None) -> Case[AttributeChangeResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_attribute_defect, '__module__', "dex_connectors.brevo.brevomock")

def update_attribute_retry(failure: Failure, after_seconds: float = 0) -> Case[AttributeChangeResult]:
    return Case.retry(failure, after_seconds)

setattr(update_attribute_retry, '__module__', "dex_connectors.brevo.brevomock")

def update_attribute_updated_default() -> Case[AttributeChangeResult]:
    return Case.branch_result(UPDATED, AttributeChangeResult(category='normal', name='CUSTOMER_TIER'))

setattr(update_attribute_updated_default, '__module__', "dex_connectors.brevo.brevomock")

def delete_attribute_deleted(value: AttributeChangeResult, failure: Failure | None = None) -> Case[AttributeChangeResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_attribute_deleted, '__module__', "dex_connectors.brevo.brevomock")

def delete_attribute_not_found(value: AttributeChangeResult, failure: Failure | None = None) -> Case[AttributeChangeResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_attribute_not_found, '__module__', "dex_connectors.brevo.brevomock")

def delete_attribute_provider_rejected(value: AttributeChangeResult, failure: Failure | None = None) -> Case[AttributeChangeResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_attribute_provider_rejected, '__module__', "dex_connectors.brevo.brevomock")

def delete_attribute_defect(value: AttributeChangeResult, failure: Failure | None = None) -> Case[AttributeChangeResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_attribute_defect, '__module__', "dex_connectors.brevo.brevomock")

def delete_attribute_retry(failure: Failure, after_seconds: float = 0) -> Case[AttributeChangeResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_attribute_retry, '__module__', "dex_connectors.brevo.brevomock")

def delete_attribute_deleted_default() -> Case[AttributeChangeResult]:
    return Case.branch_result(DELETED, AttributeChangeResult(category='normal', name='CUSTOMER_CODE'))

setattr(delete_attribute_deleted_default, '__module__', "dex_connectors.brevo.brevomock")

def list_senders_listed(value: SendersList, failure: Failure | None = None) -> Case[SendersList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_senders_listed, '__module__', "dex_connectors.brevo.brevomock")

def list_senders_provider_rejected(value: SendersList, failure: Failure | None = None) -> Case[SendersList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_senders_provider_rejected, '__module__', "dex_connectors.brevo.brevomock")

def list_senders_invalid_response(value: SendersList, failure: Failure | None = None) -> Case[SendersList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_senders_invalid_response, '__module__', "dex_connectors.brevo.brevomock")

def list_senders_defect(value: SendersList, failure: Failure | None = None) -> Case[SendersList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_senders_defect, '__module__', "dex_connectors.brevo.brevomock")

def list_senders_retry(failure: Failure, after_seconds: float = 0) -> Case[SendersList]:
    return Case.retry(failure, after_seconds)

setattr(list_senders_retry, '__module__', "dex_connectors.brevo.brevomock")

def list_senders_listed_default() -> Case[SendersList]:
    return Case.branch_result(LISTED, SendersList(senders=(SenderIdentity(id=1, name='Support', email='support@example.com', active=True),)))

setattr(list_senders_listed_default, '__module__', "dex_connectors.brevo.brevomock")

def create_sender_created(value: SenderChangeResult, failure: Failure | None = None) -> Case[SenderChangeResult]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_sender_created, '__module__', "dex_connectors.brevo.brevomock")

def create_sender_provider_rejected(value: SenderChangeResult, failure: Failure | None = None) -> Case[SenderChangeResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_sender_provider_rejected, '__module__', "dex_connectors.brevo.brevomock")

def create_sender_defect(value: SenderChangeResult, failure: Failure | None = None) -> Case[SenderChangeResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_sender_defect, '__module__', "dex_connectors.brevo.brevomock")

def create_sender_uncertain(value: SenderChangeResult, failure: Failure) -> Case[SenderChangeResult]:
    return Case.uncertain(value, failure)

setattr(create_sender_uncertain, '__module__', "dex_connectors.brevo.brevomock")

def create_sender_retry(failure: Failure, after_seconds: float = 0) -> Case[SenderChangeResult]:
    return Case.retry(failure, after_seconds)

setattr(create_sender_retry, '__module__', "dex_connectors.brevo.brevomock")

def create_sender_created_default() -> Case[SenderChangeResult]:
    return Case.branch_result(CREATED, SenderChangeResult(id=1))

setattr(create_sender_created_default, '__module__', "dex_connectors.brevo.brevomock")

def update_sender_updated(value: SenderChangeResult, failure: Failure | None = None) -> Case[SenderChangeResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_sender_updated, '__module__', "dex_connectors.brevo.brevomock")

def update_sender_not_found(value: SenderChangeResult, failure: Failure | None = None) -> Case[SenderChangeResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_sender_not_found, '__module__', "dex_connectors.brevo.brevomock")

def update_sender_provider_rejected(value: SenderChangeResult, failure: Failure | None = None) -> Case[SenderChangeResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_sender_provider_rejected, '__module__', "dex_connectors.brevo.brevomock")

def update_sender_defect(value: SenderChangeResult, failure: Failure | None = None) -> Case[SenderChangeResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_sender_defect, '__module__', "dex_connectors.brevo.brevomock")

def update_sender_retry(failure: Failure, after_seconds: float = 0) -> Case[SenderChangeResult]:
    return Case.retry(failure, after_seconds)

setattr(update_sender_retry, '__module__', "dex_connectors.brevo.brevomock")

def update_sender_updated_default() -> Case[SenderChangeResult]:
    return Case.branch_result(UPDATED, SenderChangeResult(id=1))

setattr(update_sender_updated_default, '__module__', "dex_connectors.brevo.brevomock")

def delete_sender_deleted(value: SenderChangeResult, failure: Failure | None = None) -> Case[SenderChangeResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_sender_deleted, '__module__', "dex_connectors.brevo.brevomock")

def delete_sender_not_found(value: SenderChangeResult, failure: Failure | None = None) -> Case[SenderChangeResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_sender_not_found, '__module__', "dex_connectors.brevo.brevomock")

def delete_sender_provider_rejected(value: SenderChangeResult, failure: Failure | None = None) -> Case[SenderChangeResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_sender_provider_rejected, '__module__', "dex_connectors.brevo.brevomock")

def delete_sender_defect(value: SenderChangeResult, failure: Failure | None = None) -> Case[SenderChangeResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_sender_defect, '__module__', "dex_connectors.brevo.brevomock")

def delete_sender_retry(failure: Failure, after_seconds: float = 0) -> Case[SenderChangeResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_sender_retry, '__module__', "dex_connectors.brevo.brevomock")

def delete_sender_deleted_default() -> Case[SenderChangeResult]:
    return Case.branch_result(DELETED, SenderChangeResult(id=1))

setattr(delete_sender_deleted_default, '__module__', "dex_connectors.brevo.brevomock")

def send_email_sent(value: EmailSendResult, failure: Failure | None = None) -> Case[EmailSendResult]:
    return Case.branch_result(SENT, value, failure)

setattr(send_email_sent, '__module__', "dex_connectors.brevo.brevomock")

def send_email_provider_rejected(value: EmailSendResult, failure: Failure | None = None) -> Case[EmailSendResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_email_provider_rejected, '__module__', "dex_connectors.brevo.brevomock")

def send_email_defect(value: EmailSendResult, failure: Failure | None = None) -> Case[EmailSendResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_email_defect, '__module__', "dex_connectors.brevo.brevomock")

def send_email_uncertain(value: EmailSendResult, failure: Failure) -> Case[EmailSendResult]:
    return Case.uncertain(value, failure)

setattr(send_email_uncertain, '__module__', "dex_connectors.brevo.brevomock")

def send_email_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailSendResult]:
    return Case.retry(failure, after_seconds)

setattr(send_email_retry, '__module__', "dex_connectors.brevo.brevomock")

def send_email_sent_default() -> Case[EmailSendResult]:
    return Case.branch_result(SENT, EmailSendResult(message_id='<sample@relay.example>'))

setattr(send_email_sent_default, '__module__', "dex_connectors.brevo.brevomock")

def send_template_email_sent(value: EmailSendResult, failure: Failure | None = None) -> Case[EmailSendResult]:
    return Case.branch_result(SENT, value, failure)

setattr(send_template_email_sent, '__module__', "dex_connectors.brevo.brevomock")

def send_template_email_provider_rejected(value: EmailSendResult, failure: Failure | None = None) -> Case[EmailSendResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_template_email_provider_rejected, '__module__', "dex_connectors.brevo.brevomock")

def send_template_email_defect(value: EmailSendResult, failure: Failure | None = None) -> Case[EmailSendResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_template_email_defect, '__module__', "dex_connectors.brevo.brevomock")

def send_template_email_uncertain(value: EmailSendResult, failure: Failure) -> Case[EmailSendResult]:
    return Case.uncertain(value, failure)

setattr(send_template_email_uncertain, '__module__', "dex_connectors.brevo.brevomock")

def send_template_email_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailSendResult]:
    return Case.retry(failure, after_seconds)

setattr(send_template_email_retry, '__module__', "dex_connectors.brevo.brevomock")

def send_template_email_sent_default() -> Case[EmailSendResult]:
    return Case.branch_result(SENT, EmailSendResult(message_id='<sample-template@relay.example>'))

setattr(send_template_email_sent_default, '__module__', "dex_connectors.brevo.brevomock")

def create_or_update_contact_saved(value: ContactWriteResult, failure: Failure | None = None) -> Case[ContactWriteResult]:
    return Case.branch_result(SAVED, value, failure)

setattr(create_or_update_contact_saved, '__module__', "dex_connectors.brevo.brevomock")

def create_or_update_contact_provider_rejected(value: ContactWriteResult, failure: Failure | None = None) -> Case[ContactWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_or_update_contact_provider_rejected, '__module__', "dex_connectors.brevo.brevomock")

def create_or_update_contact_invalid_response(value: ContactWriteResult, failure: Failure | None = None) -> Case[ContactWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_or_update_contact_invalid_response, '__module__', "dex_connectors.brevo.brevomock")

def create_or_update_contact_defect(value: ContactWriteResult, failure: Failure | None = None) -> Case[ContactWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_or_update_contact_defect, '__module__', "dex_connectors.brevo.brevomock")

def create_or_update_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(create_or_update_contact_retry, '__module__', "dex_connectors.brevo.brevomock")

def create_or_update_contact_saved_default_contact() -> Case[ContactWriteResult]:
    return Case.branch_result(SAVED, ContactWriteResult(id=21, email='member@meridian.example', created=True))

setattr(create_or_update_contact_saved_default_contact, '__module__', "dex_connectors.brevo.brevomock")

def get_contact_found(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_found, '__module__', "dex_connectors.brevo.brevomock")

def get_contact_not_found(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_not_found, '__module__', "dex_connectors.brevo.brevomock")

def get_contact_provider_rejected(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_provider_rejected, '__module__', "dex_connectors.brevo.brevomock")

def get_contact_invalid_response(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_invalid_response, '__module__', "dex_connectors.brevo.brevomock")

def get_contact_defect(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_defect, '__module__', "dex_connectors.brevo.brevomock")

def get_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[Contact]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_retry, '__module__', "dex_connectors.brevo.brevomock")

def get_contact_found_default_contact() -> Case[Contact]:
    return Case.branch_result(FOUND, Contact(id=21, email='member@meridian.example'))

setattr(get_contact_found_default_contact, '__module__', "dex_connectors.brevo.brevomock")


class Mock:

    def __init__(self, connection_name: str = "brevo") -> None:
        self.create_contact_script: Mutation[CreateContactInput, ContactWriteResult] = Mutation(CREATE_CONTACT_DEFINITION)
        self.create_contact_script.default(create_contact_created_default())
        self.list_contacts_script: Query[ListContactsInput, ContactsList] = Query(LIST_CONTACTS_DEFINITION)
        self.list_contacts_script.default(list_contacts_listed_default())
        self.update_contact_script: Mutation[UpdateContactInput, ContactChangeResult] = Mutation(UPDATE_CONTACT_DEFINITION)
        self.update_contact_script.default(update_contact_updated_default())
        self.delete_contact_script: Mutation[DeleteContactInput, ContactChangeResult] = Mutation(DELETE_CONTACT_DEFINITION)
        self.delete_contact_script.default(delete_contact_deleted_default())
        self.list_attributes_script: Query[ListAttributesInput, AttributesList] = Query(LIST_ATTRIBUTES_DEFINITION)
        self.list_attributes_script.default(list_attributes_listed_default())
        self.create_attribute_script: Mutation[CreateAttributeInput, AttributeChangeResult] = Mutation(CREATE_ATTRIBUTE_DEFINITION)
        self.create_attribute_script.default(create_attribute_created_default())
        self.update_attribute_script: Mutation[UpdateAttributeInput, AttributeChangeResult] = Mutation(UPDATE_ATTRIBUTE_DEFINITION)
        self.update_attribute_script.default(update_attribute_updated_default())
        self.delete_attribute_script: Mutation[DeleteAttributeInput, AttributeChangeResult] = Mutation(DELETE_ATTRIBUTE_DEFINITION)
        self.delete_attribute_script.default(delete_attribute_deleted_default())
        self.list_senders_script: Query[ListSendersInput, SendersList] = Query(LIST_SENDERS_DEFINITION)
        self.list_senders_script.default(list_senders_listed_default())
        self.create_sender_script: Mutation[CreateSenderInput, SenderChangeResult] = Mutation(CREATE_SENDER_DEFINITION)
        self.create_sender_script.default(create_sender_created_default())
        self.update_sender_script: Mutation[UpdateSenderInput, SenderChangeResult] = Mutation(UPDATE_SENDER_DEFINITION)
        self.update_sender_script.default(update_sender_updated_default())
        self.delete_sender_script: Mutation[DeleteSenderInput, SenderChangeResult] = Mutation(DELETE_SENDER_DEFINITION)
        self.delete_sender_script.default(delete_sender_deleted_default())
        self.send_email_script: Mutation[SendEmailInput, EmailSendResult] = Mutation(SEND_EMAIL_DEFINITION)
        self.send_email_script.default(send_email_sent_default())
        self.send_template_email_script: Mutation[SendTemplateEmailInput, EmailSendResult] = Mutation(SEND_TEMPLATE_EMAIL_DEFINITION)
        self.send_template_email_script.default(send_template_email_sent_default())
        self.create_or_update_contact_script: Mutation[CreateOrUpdateContactInput, ContactWriteResult] = Mutation(CREATE_OR_UPDATE_CONTACT_DEFINITION)
        self.create_or_update_contact_script.default(create_or_update_contact_saved_default_contact())
        self.get_contact_script: Query[GetContactInput, Contact] = Query(GET_CONTACT_DEFINITION)
        self.get_contact_script.default(get_contact_found_default_contact())
        self._connection = new_connection_with_operations(
            create_contact=self.create_contact_script,
            list_contacts=self.list_contacts_script,
            update_contact=self.update_contact_script,
            delete_contact=self.delete_contact_script,
            list_attributes=self.list_attributes_script,
            create_attribute=self.create_attribute_script,
            update_attribute=self.update_attribute_script,
            delete_attribute=self.delete_attribute_script,
            list_senders=self.list_senders_script,
            create_sender=self.create_sender_script,
            update_sender=self.update_sender_script,
            delete_sender=self.delete_sender_script,
            send_email=self.send_email_script,
            send_template_email=self.send_template_email_script,
            create_or_update_contact=self.create_or_update_contact_script,
            get_contact=self.get_contact_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.brevo.brevomock")

__all__ = [
    "Mock",
    "create_contact_created",
    "create_contact_provider_rejected",
    "create_contact_defect",
    "create_contact_uncertain",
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
    "update_contact_defect",
    "update_contact_retry",
    "update_contact_updated_default",
    "delete_contact_deleted",
    "delete_contact_not_found",
    "delete_contact_provider_rejected",
    "delete_contact_defect",
    "delete_contact_retry",
    "delete_contact_deleted_default",
    "list_attributes_listed",
    "list_attributes_provider_rejected",
    "list_attributes_invalid_response",
    "list_attributes_defect",
    "list_attributes_retry",
    "list_attributes_listed_default",
    "create_attribute_created",
    "create_attribute_provider_rejected",
    "create_attribute_defect",
    "create_attribute_uncertain",
    "create_attribute_retry",
    "create_attribute_created_default",
    "update_attribute_updated",
    "update_attribute_not_found",
    "update_attribute_provider_rejected",
    "update_attribute_defect",
    "update_attribute_retry",
    "update_attribute_updated_default",
    "delete_attribute_deleted",
    "delete_attribute_not_found",
    "delete_attribute_provider_rejected",
    "delete_attribute_defect",
    "delete_attribute_retry",
    "delete_attribute_deleted_default",
    "list_senders_listed",
    "list_senders_provider_rejected",
    "list_senders_invalid_response",
    "list_senders_defect",
    "list_senders_retry",
    "list_senders_listed_default",
    "create_sender_created",
    "create_sender_provider_rejected",
    "create_sender_defect",
    "create_sender_uncertain",
    "create_sender_retry",
    "create_sender_created_default",
    "update_sender_updated",
    "update_sender_not_found",
    "update_sender_provider_rejected",
    "update_sender_defect",
    "update_sender_retry",
    "update_sender_updated_default",
    "delete_sender_deleted",
    "delete_sender_not_found",
    "delete_sender_provider_rejected",
    "delete_sender_defect",
    "delete_sender_retry",
    "delete_sender_deleted_default",
    "send_email_sent",
    "send_email_provider_rejected",
    "send_email_defect",
    "send_email_uncertain",
    "send_email_retry",
    "send_email_sent_default",
    "send_template_email_sent",
    "send_template_email_provider_rejected",
    "send_template_email_defect",
    "send_template_email_uncertain",
    "send_template_email_retry",
    "send_template_email_sent_default",
    "create_or_update_contact_saved",
    "create_or_update_contact_provider_rejected",
    "create_or_update_contact_invalid_response",
    "create_or_update_contact_defect",
    "create_or_update_contact_retry",
    "create_or_update_contact_saved_default_contact",
    "get_contact_found",
    "get_contact_not_found",
    "get_contact_provider_rejected",
    "get_contact_invalid_response",
    "get_contact_defect",
    "get_contact_retry",
    "get_contact_found_default_contact",
]
