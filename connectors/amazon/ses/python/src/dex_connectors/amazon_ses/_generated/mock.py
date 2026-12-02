# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateCustomVerificationEmailTemplateInput, CreateEmailIdentityInput, CreateEmailTemplateInput, CreatedEmailIdentity, CustomVerificationEmailTemplate, CustomVerificationEmailTemplatePage, CustomVerificationEmailTemplateSummary, DeleteCustomVerificationEmailTemplateInput, DeleteEmailIdentityInput, DeleteEmailTemplateInput, DeletedEmailIdentity, DeletedEmailTemplate, EmailIdentityDetails, EmailIdentityPage, EmailIdentitySummary, EmailTemplate, EmailTemplateContent, EmailTemplatePage, EmailTemplateSummary, GetCustomVerificationEmailTemplateInput, GetEmailIdentityInput, GetEmailTemplateInput, ListCustomVerificationEmailTemplatesInput, ListEmailIdentitiesInput, ListEmailTemplatesInput, SendCustomVerificationEmailInput, SendEmailInput, SendTemplatedEmailInput, SentEmail, UpdateCustomVerificationEmailTemplateInput, UpdateEmailTemplateInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION, CREATE_EMAIL_IDENTITY_DEFINITION, CREATE_EMAIL_TEMPLATE_DEFINITION, DEFECT, DELETED, DELETE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION, DELETE_EMAIL_IDENTITY_DEFINITION, DELETE_EMAIL_TEMPLATE_DEFINITION, FOUND, GET_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION, GET_EMAIL_IDENTITY_DEFINITION, GET_EMAIL_TEMPLATE_DEFINITION, INVALID_RESPONSE, LIST_CUSTOM_VERIFICATION_EMAIL_TEMPLATES_DEFINITION, LIST_EMAIL_IDENTITIES_DEFINITION, LIST_EMAIL_TEMPLATES_DEFINITION, MISSING, PAGE, PROVIDER_REJECTED, SEND_CUSTOM_VERIFICATION_EMAIL_DEFINITION, SEND_EMAIL_DEFINITION, SEND_TEMPLATED_EMAIL_DEFINITION, SENT, UNCERTAIN, UPDATED, UPDATE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION, UPDATE_EMAIL_TEMPLATE_DEFINITION

def create_email_identity_created(value: CreatedEmailIdentity, failure: Failure | None = None) -> Case[CreatedEmailIdentity]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_email_identity_created, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_email_identity_provider_rejected(value: CreatedEmailIdentity, failure: Failure | None = None) -> Case[CreatedEmailIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_email_identity_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_email_identity_uncertain(value: CreatedEmailIdentity, failure: Failure) -> Case[CreatedEmailIdentity]:
    return Case.uncertain(value, failure)

setattr(create_email_identity_uncertain, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_email_identity_defect(value: CreatedEmailIdentity, failure: Failure | None = None) -> Case[CreatedEmailIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_email_identity_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_email_identity_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedEmailIdentity]:
    return Case.retry(failure, after_seconds)

setattr(create_email_identity_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_email_identity_created_identity() -> Case[CreatedEmailIdentity]:
    return Case.branch_result(CREATED, CreatedEmailIdentity(name='example.com', identity_type='DOMAIN', verified_for_sending=False, dkim_tokens=('token-a', 'token-b', 'token-c')))

setattr(create_email_identity_created_identity, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_email_identity_found(value: EmailIdentityDetails, failure: Failure | None = None) -> Case[EmailIdentityDetails]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_email_identity_found, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_email_identity_missing(value: EmailIdentityDetails, failure: Failure | None = None) -> Case[EmailIdentityDetails]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_email_identity_missing, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_email_identity_provider_rejected(value: EmailIdentityDetails, failure: Failure | None = None) -> Case[EmailIdentityDetails]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_email_identity_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_email_identity_invalid_response(value: EmailIdentityDetails, failure: Failure | None = None) -> Case[EmailIdentityDetails]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_email_identity_invalid_response, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_email_identity_defect(value: EmailIdentityDetails, failure: Failure | None = None) -> Case[EmailIdentityDetails]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_email_identity_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_email_identity_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailIdentityDetails]:
    return Case.retry(failure, after_seconds)

setattr(get_email_identity_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_email_identity_found_default() -> Case[EmailIdentityDetails]:
    return Case.branch_result(FOUND, EmailIdentityDetails(name='example.com', verification_status='SUCCESS'))

setattr(get_email_identity_found_default, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_email_identities_page(value: EmailIdentityPage, failure: Failure | None = None) -> Case[EmailIdentityPage]:
    return Case.branch_result(PAGE, value, failure)

setattr(list_email_identities_page, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_email_identities_provider_rejected(value: EmailIdentityPage, failure: Failure | None = None) -> Case[EmailIdentityPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_email_identities_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_email_identities_invalid_response(value: EmailIdentityPage, failure: Failure | None = None) -> Case[EmailIdentityPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_email_identities_invalid_response, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_email_identities_defect(value: EmailIdentityPage, failure: Failure | None = None) -> Case[EmailIdentityPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_email_identities_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_email_identities_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailIdentityPage]:
    return Case.retry(failure, after_seconds)

setattr(list_email_identities_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_email_identities_identity_page() -> Case[EmailIdentityPage]:
    return Case.paged(PAGE, (EmailIdentityPage(identities=(EmailIdentitySummary(name='example.com', identity_type='DOMAIN', verification_status='SUCCESS', sending_enabled=True),), next_token='page-2'), EmailIdentityPage(identities=(EmailIdentitySummary(name='example.net', identity_type='DOMAIN', verification_status='SUCCESS', sending_enabled=True),), next_token='page-3'), EmailIdentityPage(identities=(EmailIdentitySummary(name='example.org', identity_type='DOMAIN', verification_status='SUCCESS', sending_enabled=True),))))

setattr(list_email_identities_identity_page, '__module__', "dex_connectors.amazon_ses.sesmock")

def delete_email_identity_deleted(value: DeletedEmailIdentity, failure: Failure | None = None) -> Case[DeletedEmailIdentity]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_email_identity_deleted, '__module__', "dex_connectors.amazon_ses.sesmock")

def delete_email_identity_provider_rejected(value: DeletedEmailIdentity, failure: Failure | None = None) -> Case[DeletedEmailIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_email_identity_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def delete_email_identity_defect(value: DeletedEmailIdentity, failure: Failure | None = None) -> Case[DeletedEmailIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_email_identity_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def delete_email_identity_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedEmailIdentity]:
    return Case.retry(failure, after_seconds)

setattr(delete_email_identity_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def delete_email_identity_deleted_identity() -> Case[DeletedEmailIdentity]:
    return Case.branch_result(DELETED, DeletedEmailIdentity(name='example.com'))

setattr(delete_email_identity_deleted_identity, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_email_sent(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(SENT, value, failure)

setattr(send_email_sent, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_email_provider_rejected(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_email_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_email_uncertain(value: SentEmail, failure: Failure) -> Case[SentEmail]:
    return Case.uncertain(value, failure)

setattr(send_email_uncertain, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_email_defect(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_email_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_email_retry(failure: Failure, after_seconds: float = 0) -> Case[SentEmail]:
    return Case.retry(failure, after_seconds)

setattr(send_email_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_email_sent_email() -> Case[SentEmail]:
    return Case.branch_result(SENT, SentEmail(message_id='example-message-id'))

setattr(send_email_sent_email, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_email_template_created(value: EmailTemplate, failure: Failure | None = None) -> Case[EmailTemplate]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_email_template_created, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_email_template_provider_rejected(value: EmailTemplate, failure: Failure | None = None) -> Case[EmailTemplate]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_email_template_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_email_template_uncertain(value: EmailTemplate, failure: Failure) -> Case[EmailTemplate]:
    return Case.uncertain(value, failure)

setattr(create_email_template_uncertain, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_email_template_defect(value: EmailTemplate, failure: Failure | None = None) -> Case[EmailTemplate]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_email_template_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_email_template_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailTemplate]:
    return Case.retry(failure, after_seconds)

setattr(create_email_template_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_email_template_created_template() -> Case[EmailTemplate]:
    return Case.branch_result(CREATED, EmailTemplate(name='weekly-report', content=EmailTemplateContent(subject='Weekly report', text='Hello {{name}}')))

setattr(create_email_template_created_template, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_email_template_found(value: EmailTemplate, failure: Failure | None = None) -> Case[EmailTemplate]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_email_template_found, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_email_template_missing(value: EmailTemplate, failure: Failure | None = None) -> Case[EmailTemplate]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_email_template_missing, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_email_template_provider_rejected(value: EmailTemplate, failure: Failure | None = None) -> Case[EmailTemplate]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_email_template_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_email_template_invalid_response(value: EmailTemplate, failure: Failure | None = None) -> Case[EmailTemplate]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_email_template_invalid_response, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_email_template_defect(value: EmailTemplate, failure: Failure | None = None) -> Case[EmailTemplate]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_email_template_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_email_template_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailTemplate]:
    return Case.retry(failure, after_seconds)

setattr(get_email_template_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_email_template_found_template() -> Case[EmailTemplate]:
    return Case.branch_result(FOUND, EmailTemplate(name='weekly-report', content=EmailTemplateContent(subject='Weekly report', text='Hello {{name}}')))

setattr(get_email_template_found_template, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_email_templates_page(value: EmailTemplatePage, failure: Failure | None = None) -> Case[EmailTemplatePage]:
    return Case.branch_result(PAGE, value, failure)

setattr(list_email_templates_page, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_email_templates_provider_rejected(value: EmailTemplatePage, failure: Failure | None = None) -> Case[EmailTemplatePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_email_templates_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_email_templates_invalid_response(value: EmailTemplatePage, failure: Failure | None = None) -> Case[EmailTemplatePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_email_templates_invalid_response, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_email_templates_defect(value: EmailTemplatePage, failure: Failure | None = None) -> Case[EmailTemplatePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_email_templates_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_email_templates_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailTemplatePage]:
    return Case.retry(failure, after_seconds)

setattr(list_email_templates_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_email_templates_template_pages() -> Case[EmailTemplatePage]:
    return Case.paged(PAGE, (EmailTemplatePage(templates=(EmailTemplateSummary(name='weekly-report', created_at=datetime.fromisoformat("2026-10-25T09:00:00Z".replace('Z', '+00:00'))),), next_token='template-page-2'), EmailTemplatePage(templates=(EmailTemplateSummary(name='monthly-report', created_at=datetime.fromisoformat("2026-10-24T09:00:00Z".replace('Z', '+00:00'))),), next_token='template-page-3'), EmailTemplatePage(templates=(EmailTemplateSummary(name='welcome', created_at=datetime.fromisoformat("2026-10-23T09:00:00Z".replace('Z', '+00:00'))),))))

setattr(list_email_templates_template_pages, '__module__', "dex_connectors.amazon_ses.sesmock")

def update_email_template_updated(value: EmailTemplate, failure: Failure | None = None) -> Case[EmailTemplate]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_email_template_updated, '__module__', "dex_connectors.amazon_ses.sesmock")

def update_email_template_provider_rejected(value: EmailTemplate, failure: Failure | None = None) -> Case[EmailTemplate]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_email_template_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def update_email_template_defect(value: EmailTemplate, failure: Failure | None = None) -> Case[EmailTemplate]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_email_template_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def update_email_template_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailTemplate]:
    return Case.retry(failure, after_seconds)

setattr(update_email_template_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def update_email_template_updated_template() -> Case[EmailTemplate]:
    return Case.branch_result(UPDATED, EmailTemplate(name='weekly-report', content=EmailTemplateContent(subject='Updated report', text='Hello {{name}}')))

setattr(update_email_template_updated_template, '__module__', "dex_connectors.amazon_ses.sesmock")

def delete_email_template_deleted(value: DeletedEmailTemplate, failure: Failure | None = None) -> Case[DeletedEmailTemplate]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_email_template_deleted, '__module__', "dex_connectors.amazon_ses.sesmock")

def delete_email_template_provider_rejected(value: DeletedEmailTemplate, failure: Failure | None = None) -> Case[DeletedEmailTemplate]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_email_template_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def delete_email_template_defect(value: DeletedEmailTemplate, failure: Failure | None = None) -> Case[DeletedEmailTemplate]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_email_template_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def delete_email_template_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedEmailTemplate]:
    return Case.retry(failure, after_seconds)

setattr(delete_email_template_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def delete_email_template_deleted_template() -> Case[DeletedEmailTemplate]:
    return Case.branch_result(DELETED, DeletedEmailTemplate(name='weekly-report'))

setattr(delete_email_template_deleted_template, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_templated_email_sent(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(SENT, value, failure)

setattr(send_templated_email_sent, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_templated_email_provider_rejected(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_templated_email_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_templated_email_uncertain(value: SentEmail, failure: Failure) -> Case[SentEmail]:
    return Case.uncertain(value, failure)

setattr(send_templated_email_uncertain, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_templated_email_defect(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_templated_email_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_templated_email_retry(failure: Failure, after_seconds: float = 0) -> Case[SentEmail]:
    return Case.retry(failure, after_seconds)

setattr(send_templated_email_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_templated_email_sent_templated_email() -> Case[SentEmail]:
    return Case.branch_result(SENT, SentEmail(message_id='templated-example-message-id'))

setattr(send_templated_email_sent_templated_email, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_custom_verification_email_template_created(value: CustomVerificationEmailTemplate, failure: Failure | None = None) -> Case[CustomVerificationEmailTemplate]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_custom_verification_email_template_created, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_custom_verification_email_template_provider_rejected(value: CustomVerificationEmailTemplate, failure: Failure | None = None) -> Case[CustomVerificationEmailTemplate]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_custom_verification_email_template_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_custom_verification_email_template_uncertain(value: CustomVerificationEmailTemplate, failure: Failure) -> Case[CustomVerificationEmailTemplate]:
    return Case.uncertain(value, failure)

setattr(create_custom_verification_email_template_uncertain, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_custom_verification_email_template_defect(value: CustomVerificationEmailTemplate, failure: Failure | None = None) -> Case[CustomVerificationEmailTemplate]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_custom_verification_email_template_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_custom_verification_email_template_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomVerificationEmailTemplate]:
    return Case.retry(failure, after_seconds)

setattr(create_custom_verification_email_template_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def create_custom_verification_email_template_created_custom_verification() -> Case[CustomVerificationEmailTemplate]:
    return Case.branch_result(CREATED, CustomVerificationEmailTemplate(name='verify-customer', from_email_address='sender@example.com', subject='Verify your address', content='Open the link to verify.', success_redirection_url='https://example.com/success', failure_redirection_url='https://example.com/failure'))

setattr(create_custom_verification_email_template_created_custom_verification, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_custom_verification_email_template_found(value: CustomVerificationEmailTemplate, failure: Failure | None = None) -> Case[CustomVerificationEmailTemplate]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_custom_verification_email_template_found, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_custom_verification_email_template_missing(value: CustomVerificationEmailTemplate, failure: Failure | None = None) -> Case[CustomVerificationEmailTemplate]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_custom_verification_email_template_missing, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_custom_verification_email_template_provider_rejected(value: CustomVerificationEmailTemplate, failure: Failure | None = None) -> Case[CustomVerificationEmailTemplate]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_custom_verification_email_template_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_custom_verification_email_template_invalid_response(value: CustomVerificationEmailTemplate, failure: Failure | None = None) -> Case[CustomVerificationEmailTemplate]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_custom_verification_email_template_invalid_response, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_custom_verification_email_template_defect(value: CustomVerificationEmailTemplate, failure: Failure | None = None) -> Case[CustomVerificationEmailTemplate]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_custom_verification_email_template_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_custom_verification_email_template_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomVerificationEmailTemplate]:
    return Case.retry(failure, after_seconds)

setattr(get_custom_verification_email_template_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def get_custom_verification_email_template_found_custom_verification() -> Case[CustomVerificationEmailTemplate]:
    return Case.branch_result(FOUND, CustomVerificationEmailTemplate(name='verify-customer', from_email_address='sender@example.com', subject='Verify your address', content='Open the link to verify.', success_redirection_url='https://example.com/success', failure_redirection_url='https://example.com/failure'))

setattr(get_custom_verification_email_template_found_custom_verification, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_custom_verification_email_templates_page(value: CustomVerificationEmailTemplatePage, failure: Failure | None = None) -> Case[CustomVerificationEmailTemplatePage]:
    return Case.branch_result(PAGE, value, failure)

setattr(list_custom_verification_email_templates_page, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_custom_verification_email_templates_provider_rejected(value: CustomVerificationEmailTemplatePage, failure: Failure | None = None) -> Case[CustomVerificationEmailTemplatePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_custom_verification_email_templates_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_custom_verification_email_templates_invalid_response(value: CustomVerificationEmailTemplatePage, failure: Failure | None = None) -> Case[CustomVerificationEmailTemplatePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_custom_verification_email_templates_invalid_response, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_custom_verification_email_templates_defect(value: CustomVerificationEmailTemplatePage, failure: Failure | None = None) -> Case[CustomVerificationEmailTemplatePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_custom_verification_email_templates_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_custom_verification_email_templates_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomVerificationEmailTemplatePage]:
    return Case.retry(failure, after_seconds)

setattr(list_custom_verification_email_templates_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def list_custom_verification_email_templates_custom_verification_pages() -> Case[CustomVerificationEmailTemplatePage]:
    return Case.paged(PAGE, (CustomVerificationEmailTemplatePage(templates=(CustomVerificationEmailTemplateSummary(name='verify-customer', from_email_address='sender@example.com', subject='Verify your address', success_redirection_url='https://example.com/success', failure_redirection_url='https://example.com/failure'),), next_token='custom-page-2'), CustomVerificationEmailTemplatePage(templates=(CustomVerificationEmailTemplateSummary(name='verify-partner', from_email_address='sender@example.com', subject='Verify your partner address', success_redirection_url='https://example.com/success', failure_redirection_url='https://example.com/failure'),), next_token='custom-page-3'), CustomVerificationEmailTemplatePage(templates=(CustomVerificationEmailTemplateSummary(name='verify-member', from_email_address='sender@example.com', subject='Verify your member address', success_redirection_url='https://example.com/success', failure_redirection_url='https://example.com/failure'),))))

setattr(list_custom_verification_email_templates_custom_verification_pages, '__module__', "dex_connectors.amazon_ses.sesmock")

def update_custom_verification_email_template_updated(value: CustomVerificationEmailTemplate, failure: Failure | None = None) -> Case[CustomVerificationEmailTemplate]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_custom_verification_email_template_updated, '__module__', "dex_connectors.amazon_ses.sesmock")

def update_custom_verification_email_template_provider_rejected(value: CustomVerificationEmailTemplate, failure: Failure | None = None) -> Case[CustomVerificationEmailTemplate]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_custom_verification_email_template_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def update_custom_verification_email_template_defect(value: CustomVerificationEmailTemplate, failure: Failure | None = None) -> Case[CustomVerificationEmailTemplate]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_custom_verification_email_template_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def update_custom_verification_email_template_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomVerificationEmailTemplate]:
    return Case.retry(failure, after_seconds)

setattr(update_custom_verification_email_template_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def update_custom_verification_email_template_updated_custom_verification() -> Case[CustomVerificationEmailTemplate]:
    return Case.branch_result(UPDATED, CustomVerificationEmailTemplate(name='verify-customer', from_email_address='sender@example.com', subject='Confirm your address', content='Open the link to confirm.', success_redirection_url='https://example.com/success', failure_redirection_url='https://example.com/failure'))

setattr(update_custom_verification_email_template_updated_custom_verification, '__module__', "dex_connectors.amazon_ses.sesmock")

def delete_custom_verification_email_template_deleted(value: DeletedEmailTemplate, failure: Failure | None = None) -> Case[DeletedEmailTemplate]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_custom_verification_email_template_deleted, '__module__', "dex_connectors.amazon_ses.sesmock")

def delete_custom_verification_email_template_provider_rejected(value: DeletedEmailTemplate, failure: Failure | None = None) -> Case[DeletedEmailTemplate]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_custom_verification_email_template_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def delete_custom_verification_email_template_defect(value: DeletedEmailTemplate, failure: Failure | None = None) -> Case[DeletedEmailTemplate]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_custom_verification_email_template_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def delete_custom_verification_email_template_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedEmailTemplate]:
    return Case.retry(failure, after_seconds)

setattr(delete_custom_verification_email_template_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def delete_custom_verification_email_template_deleted_custom_verification() -> Case[DeletedEmailTemplate]:
    return Case.branch_result(DELETED, DeletedEmailTemplate(name='verify-customer'))

setattr(delete_custom_verification_email_template_deleted_custom_verification, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_custom_verification_email_sent(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(SENT, value, failure)

setattr(send_custom_verification_email_sent, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_custom_verification_email_provider_rejected(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_custom_verification_email_provider_rejected, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_custom_verification_email_uncertain(value: SentEmail, failure: Failure) -> Case[SentEmail]:
    return Case.uncertain(value, failure)

setattr(send_custom_verification_email_uncertain, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_custom_verification_email_defect(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_custom_verification_email_defect, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_custom_verification_email_retry(failure: Failure, after_seconds: float = 0) -> Case[SentEmail]:
    return Case.retry(failure, after_seconds)

setattr(send_custom_verification_email_retry, '__module__', "dex_connectors.amazon_ses.sesmock")

def send_custom_verification_email_sent_custom_verification() -> Case[SentEmail]:
    return Case.branch_result(SENT, SentEmail(message_id='custom-verification-message-id'))

setattr(send_custom_verification_email_sent_custom_verification, '__module__', "dex_connectors.amazon_ses.sesmock")


class Mock:

    def __init__(self, connection_name: str = "amazon-ses") -> None:
        self.create_email_identity_script: Mutation[CreateEmailIdentityInput, CreatedEmailIdentity] = Mutation(CREATE_EMAIL_IDENTITY_DEFINITION)
        self.create_email_identity_script.default(create_email_identity_created_identity())
        self.get_email_identity_script: Query[GetEmailIdentityInput, EmailIdentityDetails] = Query(GET_EMAIL_IDENTITY_DEFINITION)
        self.get_email_identity_script.default(get_email_identity_found_default())
        self.list_email_identities_script: Query[ListEmailIdentitiesInput, EmailIdentityPage] = Query(LIST_EMAIL_IDENTITIES_DEFINITION)
        self.list_email_identities_script.default(list_email_identities_identity_page())
        self.delete_email_identity_script: Mutation[DeleteEmailIdentityInput, DeletedEmailIdentity] = Mutation(DELETE_EMAIL_IDENTITY_DEFINITION)
        self.delete_email_identity_script.default(delete_email_identity_deleted_identity())
        self.send_email_script: Mutation[SendEmailInput, SentEmail] = Mutation(SEND_EMAIL_DEFINITION)
        self.send_email_script.default(send_email_sent_email())
        self.create_email_template_script: Mutation[CreateEmailTemplateInput, EmailTemplate] = Mutation(CREATE_EMAIL_TEMPLATE_DEFINITION)
        self.create_email_template_script.default(create_email_template_created_template())
        self.get_email_template_script: Query[GetEmailTemplateInput, EmailTemplate] = Query(GET_EMAIL_TEMPLATE_DEFINITION)
        self.get_email_template_script.default(get_email_template_found_template())
        self.list_email_templates_script: Query[ListEmailTemplatesInput, EmailTemplatePage] = Query(LIST_EMAIL_TEMPLATES_DEFINITION)
        self.list_email_templates_script.default(list_email_templates_template_pages())
        self.update_email_template_script: Mutation[UpdateEmailTemplateInput, EmailTemplate] = Mutation(UPDATE_EMAIL_TEMPLATE_DEFINITION)
        self.update_email_template_script.default(update_email_template_updated_template())
        self.delete_email_template_script: Mutation[DeleteEmailTemplateInput, DeletedEmailTemplate] = Mutation(DELETE_EMAIL_TEMPLATE_DEFINITION)
        self.delete_email_template_script.default(delete_email_template_deleted_template())
        self.send_templated_email_script: Mutation[SendTemplatedEmailInput, SentEmail] = Mutation(SEND_TEMPLATED_EMAIL_DEFINITION)
        self.send_templated_email_script.default(send_templated_email_sent_templated_email())
        self.create_custom_verification_email_template_script: Mutation[CreateCustomVerificationEmailTemplateInput, CustomVerificationEmailTemplate] = Mutation(CREATE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION)
        self.create_custom_verification_email_template_script.default(create_custom_verification_email_template_created_custom_verification())
        self.get_custom_verification_email_template_script: Query[GetCustomVerificationEmailTemplateInput, CustomVerificationEmailTemplate] = Query(GET_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION)
        self.get_custom_verification_email_template_script.default(get_custom_verification_email_template_found_custom_verification())
        self.list_custom_verification_email_templates_script: Query[ListCustomVerificationEmailTemplatesInput, CustomVerificationEmailTemplatePage] = Query(LIST_CUSTOM_VERIFICATION_EMAIL_TEMPLATES_DEFINITION)
        self.list_custom_verification_email_templates_script.default(list_custom_verification_email_templates_custom_verification_pages())
        self.update_custom_verification_email_template_script: Mutation[UpdateCustomVerificationEmailTemplateInput, CustomVerificationEmailTemplate] = Mutation(UPDATE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION)
        self.update_custom_verification_email_template_script.default(update_custom_verification_email_template_updated_custom_verification())
        self.delete_custom_verification_email_template_script: Mutation[DeleteCustomVerificationEmailTemplateInput, DeletedEmailTemplate] = Mutation(DELETE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION)
        self.delete_custom_verification_email_template_script.default(delete_custom_verification_email_template_deleted_custom_verification())
        self.send_custom_verification_email_script: Mutation[SendCustomVerificationEmailInput, SentEmail] = Mutation(SEND_CUSTOM_VERIFICATION_EMAIL_DEFINITION)
        self.send_custom_verification_email_script.default(send_custom_verification_email_sent_custom_verification())
        self._connection = new_connection_with_operations(
            create_email_identity=self.create_email_identity_script,
            get_email_identity=self.get_email_identity_script,
            list_email_identities=self.list_email_identities_script,
            delete_email_identity=self.delete_email_identity_script,
            send_email=self.send_email_script,
            create_email_template=self.create_email_template_script,
            get_email_template=self.get_email_template_script,
            list_email_templates=self.list_email_templates_script,
            update_email_template=self.update_email_template_script,
            delete_email_template=self.delete_email_template_script,
            send_templated_email=self.send_templated_email_script,
            create_custom_verification_email_template=self.create_custom_verification_email_template_script,
            get_custom_verification_email_template=self.get_custom_verification_email_template_script,
            list_custom_verification_email_templates=self.list_custom_verification_email_templates_script,
            update_custom_verification_email_template=self.update_custom_verification_email_template_script,
            delete_custom_verification_email_template=self.delete_custom_verification_email_template_script,
            send_custom_verification_email=self.send_custom_verification_email_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.amazon_ses.sesmock")

__all__ = [
    "Mock",
    "create_email_identity_created",
    "create_email_identity_provider_rejected",
    "create_email_identity_uncertain",
    "create_email_identity_defect",
    "create_email_identity_retry",
    "create_email_identity_created_identity",
    "get_email_identity_found",
    "get_email_identity_missing",
    "get_email_identity_provider_rejected",
    "get_email_identity_invalid_response",
    "get_email_identity_defect",
    "get_email_identity_retry",
    "get_email_identity_found_default",
    "list_email_identities_page",
    "list_email_identities_provider_rejected",
    "list_email_identities_invalid_response",
    "list_email_identities_defect",
    "list_email_identities_retry",
    "list_email_identities_identity_page",
    "delete_email_identity_deleted",
    "delete_email_identity_provider_rejected",
    "delete_email_identity_defect",
    "delete_email_identity_retry",
    "delete_email_identity_deleted_identity",
    "send_email_sent",
    "send_email_provider_rejected",
    "send_email_uncertain",
    "send_email_defect",
    "send_email_retry",
    "send_email_sent_email",
    "create_email_template_created",
    "create_email_template_provider_rejected",
    "create_email_template_uncertain",
    "create_email_template_defect",
    "create_email_template_retry",
    "create_email_template_created_template",
    "get_email_template_found",
    "get_email_template_missing",
    "get_email_template_provider_rejected",
    "get_email_template_invalid_response",
    "get_email_template_defect",
    "get_email_template_retry",
    "get_email_template_found_template",
    "list_email_templates_page",
    "list_email_templates_provider_rejected",
    "list_email_templates_invalid_response",
    "list_email_templates_defect",
    "list_email_templates_retry",
    "list_email_templates_template_pages",
    "update_email_template_updated",
    "update_email_template_provider_rejected",
    "update_email_template_defect",
    "update_email_template_retry",
    "update_email_template_updated_template",
    "delete_email_template_deleted",
    "delete_email_template_provider_rejected",
    "delete_email_template_defect",
    "delete_email_template_retry",
    "delete_email_template_deleted_template",
    "send_templated_email_sent",
    "send_templated_email_provider_rejected",
    "send_templated_email_uncertain",
    "send_templated_email_defect",
    "send_templated_email_retry",
    "send_templated_email_sent_templated_email",
    "create_custom_verification_email_template_created",
    "create_custom_verification_email_template_provider_rejected",
    "create_custom_verification_email_template_uncertain",
    "create_custom_verification_email_template_defect",
    "create_custom_verification_email_template_retry",
    "create_custom_verification_email_template_created_custom_verification",
    "get_custom_verification_email_template_found",
    "get_custom_verification_email_template_missing",
    "get_custom_verification_email_template_provider_rejected",
    "get_custom_verification_email_template_invalid_response",
    "get_custom_verification_email_template_defect",
    "get_custom_verification_email_template_retry",
    "get_custom_verification_email_template_found_custom_verification",
    "list_custom_verification_email_templates_page",
    "list_custom_verification_email_templates_provider_rejected",
    "list_custom_verification_email_templates_invalid_response",
    "list_custom_verification_email_templates_defect",
    "list_custom_verification_email_templates_retry",
    "list_custom_verification_email_templates_custom_verification_pages",
    "update_custom_verification_email_template_updated",
    "update_custom_verification_email_template_provider_rejected",
    "update_custom_verification_email_template_defect",
    "update_custom_verification_email_template_retry",
    "update_custom_verification_email_template_updated_custom_verification",
    "delete_custom_verification_email_template_deleted",
    "delete_custom_verification_email_template_provider_rejected",
    "delete_custom_verification_email_template_defect",
    "delete_custom_verification_email_template_retry",
    "delete_custom_verification_email_template_deleted_custom_verification",
    "send_custom_verification_email_sent",
    "send_custom_verification_email_provider_rejected",
    "send_custom_verification_email_uncertain",
    "send_custom_verification_email_defect",
    "send_custom_verification_email_retry",
    "send_custom_verification_email_sent_custom_verification",
]
