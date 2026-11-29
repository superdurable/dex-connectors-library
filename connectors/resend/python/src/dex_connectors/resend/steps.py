# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public operation-specific Step factories from connector.yaml."""

from collections.abc import Callable as Callable
from collections.abc import Mapping as Mapping
from typing import TypeVar as TypeVar

import dex as dex
from dex_connectors.sdk import MutationResult as MutationResult
from dex_connectors.sdk import MutationStep as MutationStep
from dex_connectors.sdk import MutationStepConfig as MutationStepConfig
from dex_connectors.sdk import QueryResult as QueryResult
from dex_connectors.sdk import QueryStep as QueryStep
from dex_connectors.sdk import QueryStepConfig as QueryStepConfig
from dex_connectors.sdk import StepAnnotations as StepAnnotations

from ._generated.steps import (
    StepInput as StepInput,
)
from ._generated.steps import new_add_contact_to_segment_step as new_add_contact_to_segment_step
from ._generated.steps import new_add_inbox_thread_labels_step as new_add_inbox_thread_labels_step
from ._generated.steps import new_batch_add_suppressions_step as new_batch_add_suppressions_step
from ._generated.steps import new_batch_remove_suppressions_step as new_batch_remove_suppressions_step
from ._generated.steps import new_cancel_broadcast_step as new_cancel_broadcast_step
from ._generated.steps import new_cancel_scheduled_email_step as new_cancel_scheduled_email_step
from ._generated.steps import new_create_automation_step as new_create_automation_step
from ._generated.steps import new_create_broadcast_step as new_create_broadcast_step
from ._generated.steps import new_create_contact_property_step as new_create_contact_property_step
from ._generated.steps import new_create_contact_step as new_create_contact_step
from ._generated.steps import new_create_domain_claim_step as new_create_domain_claim_step
from ._generated.steps import new_create_domain_step as new_create_domain_step
from ._generated.steps import new_create_event_step as new_create_event_step
from ._generated.steps import new_create_inbox_draft_step as new_create_inbox_draft_step
from ._generated.steps import new_create_inbox_label_step as new_create_inbox_label_step
from ._generated.steps import new_create_inbox_step as new_create_inbox_step
from ._generated.steps import new_create_segment_step as new_create_segment_step
from ._generated.steps import new_create_suppression_step as new_create_suppression_step
from ._generated.steps import new_create_template_step as new_create_template_step
from ._generated.steps import new_create_topic_step as new_create_topic_step
from ._generated.steps import new_create_webhook_step as new_create_webhook_step
from ._generated.steps import new_delete_automation_step as new_delete_automation_step
from ._generated.steps import new_delete_broadcast_step as new_delete_broadcast_step
from ._generated.steps import new_delete_contact_property_step as new_delete_contact_property_step
from ._generated.steps import new_delete_contact_step as new_delete_contact_step
from ._generated.steps import new_delete_domain_step as new_delete_domain_step
from ._generated.steps import new_delete_event_step as new_delete_event_step
from ._generated.steps import new_delete_inbox_draft_step as new_delete_inbox_draft_step
from ._generated.steps import new_delete_inbox_label_step as new_delete_inbox_label_step
from ._generated.steps import new_delete_inbox_step as new_delete_inbox_step
from ._generated.steps import new_delete_inbox_thread_step as new_delete_inbox_thread_step
from ._generated.steps import new_delete_segment_step as new_delete_segment_step
from ._generated.steps import new_delete_suppression_step as new_delete_suppression_step
from ._generated.steps import new_delete_template_step as new_delete_template_step
from ._generated.steps import new_delete_topic_step as new_delete_topic_step
from ._generated.steps import new_delete_webhook_step as new_delete_webhook_step
from ._generated.steps import new_duplicate_automation_step as new_duplicate_automation_step
from ._generated.steps import new_duplicate_broadcast_step as new_duplicate_broadcast_step
from ._generated.steps import new_duplicate_template_step as new_duplicate_template_step
from ._generated.steps import new_forward_inbox_thread_email_step as new_forward_inbox_thread_email_step
from ._generated.steps import new_get_automation_run_step as new_get_automation_run_step
from ._generated.steps import new_get_automation_step as new_get_automation_step
from ._generated.steps import new_get_broadcast_step as new_get_broadcast_step
from ._generated.steps import new_get_contact_import_step as new_get_contact_import_step
from ._generated.steps import new_get_contact_property_step as new_get_contact_property_step
from ._generated.steps import new_get_contact_step as new_get_contact_step
from ._generated.steps import new_get_contact_topics_step as new_get_contact_topics_step
from ._generated.steps import new_get_domain_claim_step as new_get_domain_claim_step
from ._generated.steps import new_get_domain_step as new_get_domain_step
from ._generated.steps import new_get_email_attachment_step as new_get_email_attachment_step
from ._generated.steps import new_get_email_metrics_step as new_get_email_metrics_step
from ._generated.steps import (
    new_get_email_step as new_get_email_step,
)
from ._generated.steps import new_get_event_step as new_get_event_step
from ._generated.steps import new_get_inbox_agent_step as new_get_inbox_agent_step
from ._generated.steps import new_get_inbox_draft_step as new_get_inbox_draft_step
from ._generated.steps import new_get_inbox_step as new_get_inbox_step
from ._generated.steps import new_get_inbox_thread_email_step as new_get_inbox_thread_email_step
from ._generated.steps import new_get_inbox_thread_step as new_get_inbox_thread_step
from ._generated.steps import new_get_log_step as new_get_log_step
from ._generated.steps import new_get_received_email_attachment_step as new_get_received_email_attachment_step
from ._generated.steps import new_get_received_email_step as new_get_received_email_step
from ._generated.steps import new_get_segment_step as new_get_segment_step
from ._generated.steps import new_get_suppression_step as new_get_suppression_step
from ._generated.steps import new_get_template_step as new_get_template_step
from ._generated.steps import new_get_topic_step as new_get_topic_step
from ._generated.steps import new_get_usage_step as new_get_usage_step
from ._generated.steps import new_get_webhook_event_step as new_get_webhook_event_step
from ._generated.steps import new_get_webhook_step as new_get_webhook_step
from ._generated.steps import new_list_automation_runs_step as new_list_automation_runs_step
from ._generated.steps import new_list_automations_step as new_list_automations_step
from ._generated.steps import new_list_broadcast_clicked_links_step as new_list_broadcast_clicked_links_step
from ._generated.steps import new_list_broadcast_recipients_step as new_list_broadcast_recipients_step
from ._generated.steps import new_list_broadcasts_step as new_list_broadcasts_step
from ._generated.steps import new_list_contact_imports_step as new_list_contact_imports_step
from ._generated.steps import new_list_contact_properties_step as new_list_contact_properties_step
from ._generated.steps import new_list_contact_segments_step as new_list_contact_segments_step
from ._generated.steps import new_list_contacts_step as new_list_contacts_step
from ._generated.steps import new_list_domains_step as new_list_domains_step
from ._generated.steps import new_list_email_attachments_step as new_list_email_attachments_step
from ._generated.steps import new_list_emails_step as new_list_emails_step
from ._generated.steps import new_list_events_step as new_list_events_step
from ._generated.steps import new_list_inbox_drafts_step as new_list_inbox_drafts_step
from ._generated.steps import new_list_inbox_labels_step as new_list_inbox_labels_step
from ._generated.steps import new_list_inbox_thread_emails_step as new_list_inbox_thread_emails_step
from ._generated.steps import new_list_inbox_threads_step as new_list_inbox_threads_step
from ._generated.steps import new_list_inboxes_step as new_list_inboxes_step
from ._generated.steps import new_list_logs_step as new_list_logs_step
from ._generated.steps import (
    new_list_received_email_attachments_step as new_list_received_email_attachments_step,
)
from ._generated.steps import new_list_received_emails_step as new_list_received_emails_step
from ._generated.steps import new_list_segment_contacts_step as new_list_segment_contacts_step
from ._generated.steps import new_list_segments_step as new_list_segments_step
from ._generated.steps import new_list_suppressions_step as new_list_suppressions_step
from ._generated.steps import new_list_templates_step as new_list_templates_step
from ._generated.steps import new_list_topics_step as new_list_topics_step
from ._generated.steps import new_list_webhook_event_attempts_step as new_list_webhook_event_attempts_step
from ._generated.steps import new_list_webhook_events_step as new_list_webhook_events_step
from ._generated.steps import new_list_webhooks_step as new_list_webhooks_step
from ._generated.steps import new_publish_template_step as new_publish_template_step
from ._generated.steps import new_remove_contact_from_segment_step as new_remove_contact_from_segment_step
from ._generated.steps import new_remove_inbox_thread_label_step as new_remove_inbox_thread_label_step
from ._generated.steps import new_replay_webhook_event_step as new_replay_webhook_event_step
from ._generated.steps import new_reply_inbox_thread_email_step as new_reply_inbox_thread_email_step
from ._generated.steps import new_search_inbox_threads_step as new_search_inbox_threads_step
from ._generated.steps import new_send_batch_emails_step as new_send_batch_emails_step
from ._generated.steps import new_send_broadcast_step as new_send_broadcast_step
from ._generated.steps import (
    new_send_email_step as new_send_email_step,
)
from ._generated.steps import new_send_event_step as new_send_event_step
from ._generated.steps import new_send_inbox_draft_step as new_send_inbox_draft_step
from ._generated.steps import new_set_inbox_thread_labels_step as new_set_inbox_thread_labels_step
from ._generated.steps import new_stop_automation_step as new_stop_automation_step
from ._generated.steps import new_update_automation_step as new_update_automation_step
from ._generated.steps import new_update_broadcast_step as new_update_broadcast_step
from ._generated.steps import new_update_contact_property_step as new_update_contact_property_step
from ._generated.steps import new_update_contact_step as new_update_contact_step
from ._generated.steps import new_update_contact_topics_step as new_update_contact_topics_step
from ._generated.steps import new_update_domain_step as new_update_domain_step
from ._generated.steps import new_update_event_step as new_update_event_step
from ._generated.steps import new_update_inbox_agent_step as new_update_inbox_agent_step
from ._generated.steps import new_update_inbox_draft_step as new_update_inbox_draft_step
from ._generated.steps import new_update_inbox_label_step as new_update_inbox_label_step
from ._generated.steps import new_update_inbox_step as new_update_inbox_step
from ._generated.steps import new_update_inbox_thread_step as new_update_inbox_thread_step
from ._generated.steps import new_update_scheduled_email_step as new_update_scheduled_email_step
from ._generated.steps import new_update_segment_step as new_update_segment_step
from ._generated.steps import new_update_template_step as new_update_template_step
from ._generated.steps import new_update_topic_step as new_update_topic_step
from ._generated.steps import new_update_webhook_step as new_update_webhook_step
from ._generated.steps import new_verify_domain_claim_step as new_verify_domain_claim_step
from ._generated.steps import new_verify_domain_step as new_verify_domain_step
from .connection import Connection as Connection
from .models import Email as Email
from .models import GetEmailInput as GetEmailInput
from .models import SendEmailInput as SendEmailInput
from .models import SentEmail as SentEmail

BranchTarget = TypeVar("BranchTarget")

new_send_email_step.__doc__ = "Create the typed send Step; unwired optional outcomes fail the Flow."
new_get_email_step.__doc__ = "Create the typed lookup Step; unwired optional outcomes fail the Flow."
