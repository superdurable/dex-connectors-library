# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ActivateBounceInput, Bounce, BouncePage, CreateSuppressionInput, CreateTemplateInput, DeleteSuppressionInput, DeleteTemplateInput, DeletedTemplate, GetBounceInput, GetInboundMessageDetailsInput, GetMessageDetailsInput, GetTemplateInput, InboundMessage, InboundMessageAction, InboundMessageActionInput, InboundMessagePage, ListBouncesInput, ListInboundMessagesInput, ListOutboundMessagesInput, ListSuppressionsInput, ListTemplatesInput, MessageDetails, MessagePage, SendEmailInput, SendEmailWithTemplateInput, SentEmail, Suppression, SuppressionAction, SuppressionPage, Template, TemplatePage, UpdateTemplateInput
from .definitions import CONNECTOR_ID, ACTIVATED, ACTIVATE_BOUNCE_DEFINITION, BYPASSED, BYPASS_INBOUND_MESSAGE_DEFINITION, CREATED, CREATE_SUPPRESSION_DEFINITION, CREATE_TEMPLATE_DEFINITION, DEFECT, DELETED, DELETE_SUPPRESSION_DEFINITION, DELETE_TEMPLATE_DEFINITION, FOUND, GET_BOUNCE_DEFINITION, GET_INBOUND_MESSAGE_DETAILS_DEFINITION, GET_MESSAGE_DETAILS_DEFINITION, GET_TEMPLATE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_BOUNCES_DEFINITION, LIST_INBOUND_MESSAGES_DEFINITION, LIST_OUTBOUND_MESSAGES_DEFINITION, LIST_SUPPRESSIONS_DEFINITION, LIST_TEMPLATES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, RETRIED, RETRY_INBOUND_MESSAGE_DEFINITION, SEND_EMAIL_DEFINITION, SEND_EMAIL_WITH_TEMPLATE_DEFINITION, SENT, SUPPRESSED, UNCERTAIN, UPDATED, UPDATE_TEMPLATE_DEFINITION

def list_outbound_messages_listed(value: MessagePage, failure: Failure | None = None) -> Case[MessagePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_outbound_messages_listed, '__module__', "dex_connectors.postmark.postmarkmock")

def list_outbound_messages_provider_rejected(value: MessagePage, failure: Failure | None = None) -> Case[MessagePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_outbound_messages_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def list_outbound_messages_invalid_response(value: MessagePage, failure: Failure | None = None) -> Case[MessagePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_outbound_messages_invalid_response, '__module__', "dex_connectors.postmark.postmarkmock")

def list_outbound_messages_defect(value: MessagePage, failure: Failure | None = None) -> Case[MessagePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_outbound_messages_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def list_outbound_messages_retry(failure: Failure, after_seconds: float = 0) -> Case[MessagePage]:
    return Case.retry(failure, after_seconds)

setattr(list_outbound_messages_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def list_outbound_messages_default() -> Case[MessagePage]:
    return Case.branch_result(LISTED, MessagePage(total_count=1, messages=(MessageDetails(message_id='0ac29aee-e1cd-480d-b08d-4f48548ff48d', subject='Welcome', status='Sent'),)))

setattr(list_outbound_messages_default, '__module__', "dex_connectors.postmark.postmarkmock")

def get_message_details_found(value: MessageDetails, failure: Failure | None = None) -> Case[MessageDetails]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_message_details_found, '__module__', "dex_connectors.postmark.postmarkmock")

def get_message_details_not_found(value: MessageDetails, failure: Failure | None = None) -> Case[MessageDetails]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_message_details_not_found, '__module__', "dex_connectors.postmark.postmarkmock")

def get_message_details_provider_rejected(value: MessageDetails, failure: Failure | None = None) -> Case[MessageDetails]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_message_details_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def get_message_details_invalid_response(value: MessageDetails, failure: Failure | None = None) -> Case[MessageDetails]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_message_details_invalid_response, '__module__', "dex_connectors.postmark.postmarkmock")

def get_message_details_defect(value: MessageDetails, failure: Failure | None = None) -> Case[MessageDetails]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_message_details_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def get_message_details_retry(failure: Failure, after_seconds: float = 0) -> Case[MessageDetails]:
    return Case.retry(failure, after_seconds)

setattr(get_message_details_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def get_message_details_default() -> Case[MessageDetails]:
    return Case.branch_result(FOUND, MessageDetails(message_id='0ac29aee-e1cd-480d-b08d-4f48548ff48d', subject='Welcome', status='Sent'))

setattr(get_message_details_default, '__module__', "dex_connectors.postmark.postmarkmock")

def send_email_sent(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(SENT, value, failure)

setattr(send_email_sent, '__module__', "dex_connectors.postmark.postmarkmock")

def send_email_provider_rejected(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_email_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def send_email_uncertain(value: SentEmail, failure: Failure) -> Case[SentEmail]:
    return Case.uncertain(value, failure)

setattr(send_email_uncertain, '__module__', "dex_connectors.postmark.postmarkmock")

def send_email_defect(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_email_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def send_email_retry(failure: Failure, after_seconds: float = 0) -> Case[SentEmail]:
    return Case.retry(failure, after_seconds)

setattr(send_email_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def send_email_default() -> Case[SentEmail]:
    return Case.branch_result(SENT, SentEmail(message_id='0ac29aee-e1cd-480d-b08d-4f48548ff48d', to='recipient@example.com'))

setattr(send_email_default, '__module__', "dex_connectors.postmark.postmarkmock")

def list_templates_listed(value: TemplatePage, failure: Failure | None = None) -> Case[TemplatePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_templates_listed, '__module__', "dex_connectors.postmark.postmarkmock")

def list_templates_provider_rejected(value: TemplatePage, failure: Failure | None = None) -> Case[TemplatePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_templates_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def list_templates_invalid_response(value: TemplatePage, failure: Failure | None = None) -> Case[TemplatePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_templates_invalid_response, '__module__', "dex_connectors.postmark.postmarkmock")

def list_templates_defect(value: TemplatePage, failure: Failure | None = None) -> Case[TemplatePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_templates_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def list_templates_retry(failure: Failure, after_seconds: float = 0) -> Case[TemplatePage]:
    return Case.retry(failure, after_seconds)

setattr(list_templates_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def list_templates_default() -> Case[TemplatePage]:
    return Case.branch_result(LISTED, TemplatePage(total_count=1, templates=(Template(template_id=1234, name='Welcome', alias='welcome-v1', active=True),)))

setattr(list_templates_default, '__module__', "dex_connectors.postmark.postmarkmock")

def get_template_found(value: Template, failure: Failure | None = None) -> Case[Template]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_template_found, '__module__', "dex_connectors.postmark.postmarkmock")

def get_template_provider_rejected(value: Template, failure: Failure | None = None) -> Case[Template]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_template_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def get_template_invalid_response(value: Template, failure: Failure | None = None) -> Case[Template]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_template_invalid_response, '__module__', "dex_connectors.postmark.postmarkmock")

def get_template_defect(value: Template, failure: Failure | None = None) -> Case[Template]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_template_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def get_template_retry(failure: Failure, after_seconds: float = 0) -> Case[Template]:
    return Case.retry(failure, after_seconds)

setattr(get_template_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def get_template_default() -> Case[Template]:
    return Case.branch_result(FOUND, Template(template_id=1234, name='Welcome', alias='welcome-v1', active=True))

setattr(get_template_default, '__module__', "dex_connectors.postmark.postmarkmock")

def create_template_created(value: Template, failure: Failure | None = None) -> Case[Template]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_template_created, '__module__', "dex_connectors.postmark.postmarkmock")

def create_template_provider_rejected(value: Template, failure: Failure | None = None) -> Case[Template]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_template_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def create_template_uncertain(value: Template, failure: Failure) -> Case[Template]:
    return Case.uncertain(value, failure)

setattr(create_template_uncertain, '__module__', "dex_connectors.postmark.postmarkmock")

def create_template_defect(value: Template, failure: Failure | None = None) -> Case[Template]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_template_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def create_template_retry(failure: Failure, after_seconds: float = 0) -> Case[Template]:
    return Case.retry(failure, after_seconds)

setattr(create_template_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def create_template_default() -> Case[Template]:
    return Case.branch_result(CREATED, Template(template_id=1234, name='Welcome', alias='dex-1234', active=True))

setattr(create_template_default, '__module__', "dex_connectors.postmark.postmarkmock")

def update_template_updated(value: Template, failure: Failure | None = None) -> Case[Template]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_template_updated, '__module__', "dex_connectors.postmark.postmarkmock")

def update_template_provider_rejected(value: Template, failure: Failure | None = None) -> Case[Template]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_template_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def update_template_invalid_response(value: Template, failure: Failure | None = None) -> Case[Template]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_template_invalid_response, '__module__', "dex_connectors.postmark.postmarkmock")

def update_template_defect(value: Template, failure: Failure | None = None) -> Case[Template]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_template_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def update_template_retry(failure: Failure, after_seconds: float = 0) -> Case[Template]:
    return Case.retry(failure, after_seconds)

setattr(update_template_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def update_template_default() -> Case[Template]:
    return Case.branch_result(UPDATED, Template(template_id=1234, name='Welcome revised', alias='welcome-v1', active=True))

setattr(update_template_default, '__module__', "dex_connectors.postmark.postmarkmock")

def delete_template_deleted(value: DeletedTemplate, failure: Failure | None = None) -> Case[DeletedTemplate]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_template_deleted, '__module__', "dex_connectors.postmark.postmarkmock")

def delete_template_provider_rejected(value: DeletedTemplate, failure: Failure | None = None) -> Case[DeletedTemplate]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_template_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def delete_template_defect(value: DeletedTemplate, failure: Failure | None = None) -> Case[DeletedTemplate]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_template_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def delete_template_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedTemplate]:
    return Case.retry(failure, after_seconds)

setattr(delete_template_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def delete_template_default() -> Case[DeletedTemplate]:
    return Case.branch_result(DELETED, DeletedTemplate(deleted=True))

setattr(delete_template_default, '__module__', "dex_connectors.postmark.postmarkmock")

def list_bounces_listed(value: BouncePage, failure: Failure | None = None) -> Case[BouncePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_bounces_listed, '__module__', "dex_connectors.postmark.postmarkmock")

def list_bounces_provider_rejected(value: BouncePage, failure: Failure | None = None) -> Case[BouncePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_bounces_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def list_bounces_invalid_response(value: BouncePage, failure: Failure | None = None) -> Case[BouncePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_bounces_invalid_response, '__module__', "dex_connectors.postmark.postmarkmock")

def list_bounces_defect(value: BouncePage, failure: Failure | None = None) -> Case[BouncePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_bounces_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def list_bounces_retry(failure: Failure, after_seconds: float = 0) -> Case[BouncePage]:
    return Case.retry(failure, after_seconds)

setattr(list_bounces_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def list_bounces_default() -> Case[BouncePage]:
    return Case.branch_result(LISTED, BouncePage(total_count=1, bounces=(Bounce(id=692560173, type='HardBounce', email='recipient@example.com', inactive=True, can_activate=True),)))

setattr(list_bounces_default, '__module__', "dex_connectors.postmark.postmarkmock")

def get_bounce_found(value: Bounce, failure: Failure | None = None) -> Case[Bounce]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_bounce_found, '__module__', "dex_connectors.postmark.postmarkmock")

def get_bounce_provider_rejected(value: Bounce, failure: Failure | None = None) -> Case[Bounce]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_bounce_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def get_bounce_invalid_response(value: Bounce, failure: Failure | None = None) -> Case[Bounce]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_bounce_invalid_response, '__module__', "dex_connectors.postmark.postmarkmock")

def get_bounce_defect(value: Bounce, failure: Failure | None = None) -> Case[Bounce]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_bounce_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def get_bounce_retry(failure: Failure, after_seconds: float = 0) -> Case[Bounce]:
    return Case.retry(failure, after_seconds)

setattr(get_bounce_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def get_bounce_default() -> Case[Bounce]:
    return Case.branch_result(FOUND, Bounce(id=692560173, type='HardBounce', email='recipient@example.com', inactive=True, can_activate=True))

setattr(get_bounce_default, '__module__', "dex_connectors.postmark.postmarkmock")

def activate_bounce_activated(value: Bounce, failure: Failure | None = None) -> Case[Bounce]:
    return Case.branch_result(ACTIVATED, value, failure)

setattr(activate_bounce_activated, '__module__', "dex_connectors.postmark.postmarkmock")

def activate_bounce_provider_rejected(value: Bounce, failure: Failure | None = None) -> Case[Bounce]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(activate_bounce_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def activate_bounce_invalid_response(value: Bounce, failure: Failure | None = None) -> Case[Bounce]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(activate_bounce_invalid_response, '__module__', "dex_connectors.postmark.postmarkmock")

def activate_bounce_defect(value: Bounce, failure: Failure | None = None) -> Case[Bounce]:
    return Case.branch_result(DEFECT, value, failure)

setattr(activate_bounce_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def activate_bounce_retry(failure: Failure, after_seconds: float = 0) -> Case[Bounce]:
    return Case.retry(failure, after_seconds)

setattr(activate_bounce_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def activate_bounce_default() -> Case[Bounce]:
    return Case.branch_result(ACTIVATED, Bounce(id=692560173, type='HardBounce', email='recipient@example.com', inactive=False, can_activate=True))

setattr(activate_bounce_default, '__module__', "dex_connectors.postmark.postmarkmock")

def list_suppressions_listed(value: SuppressionPage, failure: Failure | None = None) -> Case[SuppressionPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_suppressions_listed, '__module__', "dex_connectors.postmark.postmarkmock")

def list_suppressions_provider_rejected(value: SuppressionPage, failure: Failure | None = None) -> Case[SuppressionPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_suppressions_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def list_suppressions_invalid_response(value: SuppressionPage, failure: Failure | None = None) -> Case[SuppressionPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_suppressions_invalid_response, '__module__', "dex_connectors.postmark.postmarkmock")

def list_suppressions_defect(value: SuppressionPage, failure: Failure | None = None) -> Case[SuppressionPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_suppressions_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def list_suppressions_retry(failure: Failure, after_seconds: float = 0) -> Case[SuppressionPage]:
    return Case.retry(failure, after_seconds)

setattr(list_suppressions_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def list_suppressions_default() -> Case[SuppressionPage]:
    return Case.branch_result(LISTED, SuppressionPage(suppressions=(Suppression(email_address='recipient@example.com', suppression_reason='ManualSuppression', origin='Customer'),)))

setattr(list_suppressions_default, '__module__', "dex_connectors.postmark.postmarkmock")

def create_suppression_suppressed(value: SuppressionAction, failure: Failure | None = None) -> Case[SuppressionAction]:
    return Case.branch_result(SUPPRESSED, value, failure)

setattr(create_suppression_suppressed, '__module__', "dex_connectors.postmark.postmarkmock")

def create_suppression_provider_rejected(value: SuppressionAction, failure: Failure | None = None) -> Case[SuppressionAction]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_suppression_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def create_suppression_invalid_response(value: SuppressionAction, failure: Failure | None = None) -> Case[SuppressionAction]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_suppression_invalid_response, '__module__', "dex_connectors.postmark.postmarkmock")

def create_suppression_defect(value: SuppressionAction, failure: Failure | None = None) -> Case[SuppressionAction]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_suppression_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def create_suppression_retry(failure: Failure, after_seconds: float = 0) -> Case[SuppressionAction]:
    return Case.retry(failure, after_seconds)

setattr(create_suppression_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def create_suppression_default() -> Case[SuppressionAction]:
    return Case.branch_result(SUPPRESSED, SuppressionAction(email_address='recipient@example.com', status='Suppressed'))

setattr(create_suppression_default, '__module__', "dex_connectors.postmark.postmarkmock")

def delete_suppression_deleted(value: SuppressionAction, failure: Failure | None = None) -> Case[SuppressionAction]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_suppression_deleted, '__module__', "dex_connectors.postmark.postmarkmock")

def delete_suppression_provider_rejected(value: SuppressionAction, failure: Failure | None = None) -> Case[SuppressionAction]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_suppression_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def delete_suppression_invalid_response(value: SuppressionAction, failure: Failure | None = None) -> Case[SuppressionAction]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_suppression_invalid_response, '__module__', "dex_connectors.postmark.postmarkmock")

def delete_suppression_defect(value: SuppressionAction, failure: Failure | None = None) -> Case[SuppressionAction]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_suppression_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def delete_suppression_retry(failure: Failure, after_seconds: float = 0) -> Case[SuppressionAction]:
    return Case.retry(failure, after_seconds)

setattr(delete_suppression_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def delete_suppression_default() -> Case[SuppressionAction]:
    return Case.branch_result(DELETED, SuppressionAction(email_address='recipient@example.com', status='Deleted'))

setattr(delete_suppression_default, '__module__', "dex_connectors.postmark.postmarkmock")

def send_email_with_template_sent(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(SENT, value, failure)

setattr(send_email_with_template_sent, '__module__', "dex_connectors.postmark.postmarkmock")

def send_email_with_template_provider_rejected(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_email_with_template_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def send_email_with_template_uncertain(value: SentEmail, failure: Failure) -> Case[SentEmail]:
    return Case.uncertain(value, failure)

setattr(send_email_with_template_uncertain, '__module__', "dex_connectors.postmark.postmarkmock")

def send_email_with_template_defect(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_email_with_template_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def send_email_with_template_retry(failure: Failure, after_seconds: float = 0) -> Case[SentEmail]:
    return Case.retry(failure, after_seconds)

setattr(send_email_with_template_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def send_email_with_template_default() -> Case[SentEmail]:
    return Case.branch_result(SENT, SentEmail(message_id='0ac29aee-e1cd-480d-b08d-4f48548ff48d', to='recipient@example.com'))

setattr(send_email_with_template_default, '__module__', "dex_connectors.postmark.postmarkmock")

def list_inbound_messages_listed(value: InboundMessagePage, failure: Failure | None = None) -> Case[InboundMessagePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_inbound_messages_listed, '__module__', "dex_connectors.postmark.postmarkmock")

def list_inbound_messages_provider_rejected(value: InboundMessagePage, failure: Failure | None = None) -> Case[InboundMessagePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_inbound_messages_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def list_inbound_messages_invalid_response(value: InboundMessagePage, failure: Failure | None = None) -> Case[InboundMessagePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_inbound_messages_invalid_response, '__module__', "dex_connectors.postmark.postmarkmock")

def list_inbound_messages_defect(value: InboundMessagePage, failure: Failure | None = None) -> Case[InboundMessagePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_inbound_messages_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def list_inbound_messages_retry(failure: Failure, after_seconds: float = 0) -> Case[InboundMessagePage]:
    return Case.retry(failure, after_seconds)

setattr(list_inbound_messages_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def list_inbound_messages_default() -> Case[InboundMessagePage]:
    return Case.branch_result(LISTED, InboundMessagePage(total_count=1, inbound_messages=(InboundMessage(message_id='cc5727a0-ea30-4e79-baea-aa43c9628ac4', from_='sender@example.com', to='inbox@example.com', subject='Request', status='Processed'),)))

setattr(list_inbound_messages_default, '__module__', "dex_connectors.postmark.postmarkmock")

def get_inbound_message_details_found(value: InboundMessage, failure: Failure | None = None) -> Case[InboundMessage]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_inbound_message_details_found, '__module__', "dex_connectors.postmark.postmarkmock")

def get_inbound_message_details_not_found(value: InboundMessage, failure: Failure | None = None) -> Case[InboundMessage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_inbound_message_details_not_found, '__module__', "dex_connectors.postmark.postmarkmock")

def get_inbound_message_details_provider_rejected(value: InboundMessage, failure: Failure | None = None) -> Case[InboundMessage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_inbound_message_details_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def get_inbound_message_details_invalid_response(value: InboundMessage, failure: Failure | None = None) -> Case[InboundMessage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_inbound_message_details_invalid_response, '__module__', "dex_connectors.postmark.postmarkmock")

def get_inbound_message_details_defect(value: InboundMessage, failure: Failure | None = None) -> Case[InboundMessage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_inbound_message_details_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def get_inbound_message_details_retry(failure: Failure, after_seconds: float = 0) -> Case[InboundMessage]:
    return Case.retry(failure, after_seconds)

setattr(get_inbound_message_details_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def get_inbound_message_details_default() -> Case[InboundMessage]:
    return Case.branch_result(FOUND, InboundMessage(message_id='cc5727a0-ea30-4e79-baea-aa43c9628ac4', from_='sender@example.com', to='inbox@example.com', subject='Request', status='Processed'))

setattr(get_inbound_message_details_default, '__module__', "dex_connectors.postmark.postmarkmock")

def bypass_inbound_message_bypassed(value: InboundMessageAction, failure: Failure | None = None) -> Case[InboundMessageAction]:
    return Case.branch_result(BYPASSED, value, failure)

setattr(bypass_inbound_message_bypassed, '__module__', "dex_connectors.postmark.postmarkmock")

def bypass_inbound_message_provider_rejected(value: InboundMessageAction, failure: Failure | None = None) -> Case[InboundMessageAction]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(bypass_inbound_message_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def bypass_inbound_message_uncertain(value: InboundMessageAction, failure: Failure) -> Case[InboundMessageAction]:
    return Case.uncertain(value, failure)

setattr(bypass_inbound_message_uncertain, '__module__', "dex_connectors.postmark.postmarkmock")

def bypass_inbound_message_defect(value: InboundMessageAction, failure: Failure | None = None) -> Case[InboundMessageAction]:
    return Case.branch_result(DEFECT, value, failure)

setattr(bypass_inbound_message_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def bypass_inbound_message_retry(failure: Failure, after_seconds: float = 0) -> Case[InboundMessageAction]:
    return Case.retry(failure, after_seconds)

setattr(bypass_inbound_message_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def bypass_inbound_message_default() -> Case[InboundMessageAction]:
    return Case.branch_result(BYPASSED, InboundMessageAction(message_id='cc5727a0-ea30-4e79-baea-aa43c9628ac4', accepted=True))

setattr(bypass_inbound_message_default, '__module__', "dex_connectors.postmark.postmarkmock")

def retry_inbound_message_retried(value: InboundMessageAction, failure: Failure | None = None) -> Case[InboundMessageAction]:
    return Case.branch_result(RETRIED, value, failure)

setattr(retry_inbound_message_retried, '__module__', "dex_connectors.postmark.postmarkmock")

def retry_inbound_message_provider_rejected(value: InboundMessageAction, failure: Failure | None = None) -> Case[InboundMessageAction]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(retry_inbound_message_provider_rejected, '__module__', "dex_connectors.postmark.postmarkmock")

def retry_inbound_message_uncertain(value: InboundMessageAction, failure: Failure) -> Case[InboundMessageAction]:
    return Case.uncertain(value, failure)

setattr(retry_inbound_message_uncertain, '__module__', "dex_connectors.postmark.postmarkmock")

def retry_inbound_message_defect(value: InboundMessageAction, failure: Failure | None = None) -> Case[InboundMessageAction]:
    return Case.branch_result(DEFECT, value, failure)

setattr(retry_inbound_message_defect, '__module__', "dex_connectors.postmark.postmarkmock")

def retry_inbound_message_retry(failure: Failure, after_seconds: float = 0) -> Case[InboundMessageAction]:
    return Case.retry(failure, after_seconds)

setattr(retry_inbound_message_retry, '__module__', "dex_connectors.postmark.postmarkmock")

def retry_inbound_message_default() -> Case[InboundMessageAction]:
    return Case.branch_result(RETRIED, InboundMessageAction(message_id='cc5727a0-ea30-4e79-baea-aa43c9628ac4', accepted=True))

setattr(retry_inbound_message_default, '__module__', "dex_connectors.postmark.postmarkmock")


class Mock:

    def __init__(self, connection_name: str = "postmark") -> None:
        self.list_outbound_messages_script: Query[ListOutboundMessagesInput, MessagePage] = Query(LIST_OUTBOUND_MESSAGES_DEFINITION)
        self.list_outbound_messages_script.default(list_outbound_messages_default())
        self.get_message_details_script: Query[GetMessageDetailsInput, MessageDetails] = Query(GET_MESSAGE_DETAILS_DEFINITION)
        self.get_message_details_script.default(get_message_details_default())
        self.send_email_script: Mutation[SendEmailInput, SentEmail] = Mutation(SEND_EMAIL_DEFINITION)
        self.send_email_script.default(send_email_default())
        self.list_templates_script: Query[ListTemplatesInput, TemplatePage] = Query(LIST_TEMPLATES_DEFINITION)
        self.list_templates_script.default(list_templates_default())
        self.get_template_script: Query[GetTemplateInput, Template] = Query(GET_TEMPLATE_DEFINITION)
        self.get_template_script.default(get_template_default())
        self.create_template_script: Mutation[CreateTemplateInput, Template] = Mutation(CREATE_TEMPLATE_DEFINITION)
        self.create_template_script.default(create_template_default())
        self.update_template_script: Mutation[UpdateTemplateInput, Template] = Mutation(UPDATE_TEMPLATE_DEFINITION)
        self.update_template_script.default(update_template_default())
        self.delete_template_script: Mutation[DeleteTemplateInput, DeletedTemplate] = Mutation(DELETE_TEMPLATE_DEFINITION)
        self.delete_template_script.default(delete_template_default())
        self.list_bounces_script: Query[ListBouncesInput, BouncePage] = Query(LIST_BOUNCES_DEFINITION)
        self.list_bounces_script.default(list_bounces_default())
        self.get_bounce_script: Query[GetBounceInput, Bounce] = Query(GET_BOUNCE_DEFINITION)
        self.get_bounce_script.default(get_bounce_default())
        self.activate_bounce_script: Mutation[ActivateBounceInput, Bounce] = Mutation(ACTIVATE_BOUNCE_DEFINITION)
        self.activate_bounce_script.default(activate_bounce_default())
        self.list_suppressions_script: Query[ListSuppressionsInput, SuppressionPage] = Query(LIST_SUPPRESSIONS_DEFINITION)
        self.list_suppressions_script.default(list_suppressions_default())
        self.create_suppression_script: Mutation[CreateSuppressionInput, SuppressionAction] = Mutation(CREATE_SUPPRESSION_DEFINITION)
        self.create_suppression_script.default(create_suppression_default())
        self.delete_suppression_script: Mutation[DeleteSuppressionInput, SuppressionAction] = Mutation(DELETE_SUPPRESSION_DEFINITION)
        self.delete_suppression_script.default(delete_suppression_default())
        self.send_email_with_template_script: Mutation[SendEmailWithTemplateInput, SentEmail] = Mutation(SEND_EMAIL_WITH_TEMPLATE_DEFINITION)
        self.send_email_with_template_script.default(send_email_with_template_default())
        self.list_inbound_messages_script: Query[ListInboundMessagesInput, InboundMessagePage] = Query(LIST_INBOUND_MESSAGES_DEFINITION)
        self.list_inbound_messages_script.default(list_inbound_messages_default())
        self.get_inbound_message_details_script: Query[GetInboundMessageDetailsInput, InboundMessage] = Query(GET_INBOUND_MESSAGE_DETAILS_DEFINITION)
        self.get_inbound_message_details_script.default(get_inbound_message_details_default())
        self.bypass_inbound_message_script: Mutation[InboundMessageActionInput, InboundMessageAction] = Mutation(BYPASS_INBOUND_MESSAGE_DEFINITION)
        self.bypass_inbound_message_script.default(bypass_inbound_message_default())
        self.retry_inbound_message_script: Mutation[InboundMessageActionInput, InboundMessageAction] = Mutation(RETRY_INBOUND_MESSAGE_DEFINITION)
        self.retry_inbound_message_script.default(retry_inbound_message_default())
        self._connection = new_connection_with_operations(
            list_outbound_messages=self.list_outbound_messages_script,
            get_message_details=self.get_message_details_script,
            send_email=self.send_email_script,
            list_templates=self.list_templates_script,
            get_template=self.get_template_script,
            create_template=self.create_template_script,
            update_template=self.update_template_script,
            delete_template=self.delete_template_script,
            list_bounces=self.list_bounces_script,
            get_bounce=self.get_bounce_script,
            activate_bounce=self.activate_bounce_script,
            list_suppressions=self.list_suppressions_script,
            create_suppression=self.create_suppression_script,
            delete_suppression=self.delete_suppression_script,
            send_email_with_template=self.send_email_with_template_script,
            list_inbound_messages=self.list_inbound_messages_script,
            get_inbound_message_details=self.get_inbound_message_details_script,
            bypass_inbound_message=self.bypass_inbound_message_script,
            retry_inbound_message=self.retry_inbound_message_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.postmark.postmarkmock")

__all__ = [
    "Mock",
    "list_outbound_messages_listed",
    "list_outbound_messages_provider_rejected",
    "list_outbound_messages_invalid_response",
    "list_outbound_messages_defect",
    "list_outbound_messages_retry",
    "list_outbound_messages_default",
    "get_message_details_found",
    "get_message_details_not_found",
    "get_message_details_provider_rejected",
    "get_message_details_invalid_response",
    "get_message_details_defect",
    "get_message_details_retry",
    "get_message_details_default",
    "send_email_sent",
    "send_email_provider_rejected",
    "send_email_uncertain",
    "send_email_defect",
    "send_email_retry",
    "send_email_default",
    "list_templates_listed",
    "list_templates_provider_rejected",
    "list_templates_invalid_response",
    "list_templates_defect",
    "list_templates_retry",
    "list_templates_default",
    "get_template_found",
    "get_template_provider_rejected",
    "get_template_invalid_response",
    "get_template_defect",
    "get_template_retry",
    "get_template_default",
    "create_template_created",
    "create_template_provider_rejected",
    "create_template_uncertain",
    "create_template_defect",
    "create_template_retry",
    "create_template_default",
    "update_template_updated",
    "update_template_provider_rejected",
    "update_template_invalid_response",
    "update_template_defect",
    "update_template_retry",
    "update_template_default",
    "delete_template_deleted",
    "delete_template_provider_rejected",
    "delete_template_defect",
    "delete_template_retry",
    "delete_template_default",
    "list_bounces_listed",
    "list_bounces_provider_rejected",
    "list_bounces_invalid_response",
    "list_bounces_defect",
    "list_bounces_retry",
    "list_bounces_default",
    "get_bounce_found",
    "get_bounce_provider_rejected",
    "get_bounce_invalid_response",
    "get_bounce_defect",
    "get_bounce_retry",
    "get_bounce_default",
    "activate_bounce_activated",
    "activate_bounce_provider_rejected",
    "activate_bounce_invalid_response",
    "activate_bounce_defect",
    "activate_bounce_retry",
    "activate_bounce_default",
    "list_suppressions_listed",
    "list_suppressions_provider_rejected",
    "list_suppressions_invalid_response",
    "list_suppressions_defect",
    "list_suppressions_retry",
    "list_suppressions_default",
    "create_suppression_suppressed",
    "create_suppression_provider_rejected",
    "create_suppression_invalid_response",
    "create_suppression_defect",
    "create_suppression_retry",
    "create_suppression_default",
    "delete_suppression_deleted",
    "delete_suppression_provider_rejected",
    "delete_suppression_invalid_response",
    "delete_suppression_defect",
    "delete_suppression_retry",
    "delete_suppression_default",
    "send_email_with_template_sent",
    "send_email_with_template_provider_rejected",
    "send_email_with_template_uncertain",
    "send_email_with_template_defect",
    "send_email_with_template_retry",
    "send_email_with_template_default",
    "list_inbound_messages_listed",
    "list_inbound_messages_provider_rejected",
    "list_inbound_messages_invalid_response",
    "list_inbound_messages_defect",
    "list_inbound_messages_retry",
    "list_inbound_messages_default",
    "get_inbound_message_details_found",
    "get_inbound_message_details_not_found",
    "get_inbound_message_details_provider_rejected",
    "get_inbound_message_details_invalid_response",
    "get_inbound_message_details_defect",
    "get_inbound_message_details_retry",
    "get_inbound_message_details_default",
    "bypass_inbound_message_bypassed",
    "bypass_inbound_message_provider_rejected",
    "bypass_inbound_message_uncertain",
    "bypass_inbound_message_defect",
    "bypass_inbound_message_retry",
    "bypass_inbound_message_default",
    "retry_inbound_message_retried",
    "retry_inbound_message_provider_rejected",
    "retry_inbound_message_uncertain",
    "retry_inbound_message_defect",
    "retry_inbound_message_retry",
    "retry_inbound_message_default",
]
