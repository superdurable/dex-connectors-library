// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Query and delete Resend resources through Dex Steps.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
mod templates;
pub use templates::*;
mod webhooks;
pub use webhooks::*;
mod inboxes;
pub use inboxes::*;
mod automations;
pub use automations::*;
mod contacts;
pub use contacts::*;
mod email_reads;
pub use email_reads::*;
mod account_reads;
pub use account_reads::*;
mod inbox_message_queries;
pub use inbox_message_queries::*;
mod broadcast_recipient_queries;
pub use broadcast_recipient_queries::*;
mod contact_property_queries;
pub use contact_property_queries::*;
mod event_queries;
pub use event_queries::*;
mod reporting_queries;
pub use reporting_queries::*;
mod thread_mutations;
pub use thread_mutations::*;
mod resource_updates;
pub use resource_updates::*;
mod inbox_message_writes;
pub use inbox_message_writes::*;
mod email_delivery;
mod limited_writes;
mod resource_creation_details;
mod resource_creations;
pub use limited_writes::*;
pub use resource_creations::*;
mod resource_actions;
pub use email_delivery::*;
pub use resource_actions::*;
mod resource_deletions;
pub use resource_deletions::*;
mod queries;
mod resource_query_parameters;
use dex_connectors_sdk as sdk;
pub use queries::*;
use sdk::projectconfig::{
    ConnectionKey, LoadedProject, ProjectConfigError, ProjectCredentialProvider,
};
use sdk::providerhttp::{
    AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
    is_header_safe_credential, parse_retry_after, read_bounded_body, validate_base_url,
};
use sdk::{
    Call, CredentialError, CredentialProvider, Failure, FailureKind, QueryAttempt, Receipt,
    SecretString, ValidationError,
};
use std::sync::Arc;
use std::time::{Duration, SystemTime};

/// Resend API settings shared by calls on one connection.
pub struct Config {
    /// API base URL. An empty string selects Resend's HTTPS endpoint.
    pub base_url: String,
    /// Maximum time per request. Zero selects 15 seconds.
    pub timeout: Duration,
    /// Maximum successful response body in bytes. Zero selects 2 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.resend.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 2_097_152,
        }
    }
}

/// Private material resolved from the named Dex connection on each attempt.
#[derive(Clone)]
pub struct Credentials {
    /// Resend API key authorized for the requested resource.
    pub api_key: SecretString,
}

/// Shared immutable Resend settings, credential source and redirect-safe HTTP client.
pub struct Client {
    base_url: String,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    max_response_bytes: usize,
}

impl Client {
    /// Open a named Dex project connection. Credential rotations apply on its next provider call.
    pub fn from_project(
        project: &LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = ConnectionKey::new("resend", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Resend connection is missing")?;
        if entry.provider != "resend" {
            return Err("Resend connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Resend API URL")?.into()
                }
                "timeout" | "maxResponseBytes" if value.as_i64() == Some(0) => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid Resend timeout")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Resend response limit")?
                }
                _ => return Err("unknown Resend configuration field".into()),
            }
        }
        let credentials = ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("invalid Resend credential fields".into());
                }
                Ok(Credentials {
                    api_key: SecretString::new(
                        fields
                            .get("api_key")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("invalid Resend API key")?,
                    ),
                })
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(credentials))?)
    }

    /// Validate settings and bind per-call credentials without contacting Resend.
    pub fn new(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        if config.base_url.is_empty() {
            config.base_url = defaults.base_url;
        }
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let policy = if config.base_url.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(
            &config.base_url,
            credentials,
            http,
            config.max_response_bytes,
        )
    }

    /// Bind a caller-owned transport and API base URL. The response byte limit must be positive.
    pub fn with_http_client(
        base_url: &str,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Resend response limit must be positive",
            ));
        }
        Ok(Self {
            base_url: validate_base_url(base_url)?,
            credentials,
            http,
            max_response_bytes,
        })
    }

    /// Bind the getEmail query to this client.
    pub fn get_email(self: &Arc<Self>) -> GetEmailOperation {
        GetEmailOperation(self.clone())
    }
    /// Bind the listEmails query to this client.
    pub fn list_emails(self: &Arc<Self>) -> ListEmailsOperation {
        ListEmailsOperation(self.clone())
    }
    /// Bind the getContact query to this client.
    pub fn get_contact(self: &Arc<Self>) -> GetContactOperation {
        GetContactOperation(self.clone())
    }
    /// Bind the listContacts query to this client.
    pub fn list_contacts(self: &Arc<Self>) -> ListContactsOperation {
        ListContactsOperation(self.clone())
    }
    /// Bind the getDomain query to this client.
    pub fn get_domain(self: &Arc<Self>) -> GetDomainOperation {
        GetDomainOperation(self.clone())
    }
    /// Bind the listDomains query to this client.
    pub fn list_domains(self: &Arc<Self>) -> ListDomainsOperation {
        ListDomainsOperation(self.clone())
    }
    /// Bind the getSegment query to this client.
    pub fn get_segment(self: &Arc<Self>) -> GetSegmentOperation {
        GetSegmentOperation(self.clone())
    }
    /// Bind the listSegments query to this client.
    pub fn list_segments(self: &Arc<Self>) -> ListSegmentsOperation {
        ListSegmentsOperation(self.clone())
    }
    /// Bind the getTopic query to this client.
    pub fn get_topic(self: &Arc<Self>) -> GetTopicOperation {
        GetTopicOperation(self.clone())
    }
    /// Bind the listTopics query to this client.
    pub fn list_topics(self: &Arc<Self>) -> ListTopicsOperation {
        ListTopicsOperation(self.clone())
    }
    /// Bind the getBroadcast query to this client.
    pub fn get_broadcast(self: &Arc<Self>) -> GetBroadcastOperation {
        GetBroadcastOperation(self.clone())
    }
    /// Bind the listBroadcasts query to this client.
    pub fn list_broadcasts(self: &Arc<Self>) -> ListBroadcastsOperation {
        ListBroadcastsOperation(self.clone())
    }

    /// Bind the getTemplate query to this client.
    pub fn get_template(self: &Arc<Self>) -> GetTemplateOperation {
        GetTemplateOperation(self.clone())
    }
    /// Bind the listTemplates query to this client.
    pub fn list_templates(self: &Arc<Self>) -> ListTemplatesOperation {
        ListTemplatesOperation(self.clone())
    }
    /// Bind the getWebhook query to this client.
    pub fn get_webhook(self: &Arc<Self>) -> GetWebhookOperation {
        GetWebhookOperation(self.clone())
    }
    /// Bind the listWebhooks query to this client.
    pub fn list_webhooks(self: &Arc<Self>) -> ListWebhooksOperation {
        ListWebhooksOperation(self.clone())
    }
    /// Bind the getWebhookEvent query to this client.
    pub fn get_webhook_event(self: &Arc<Self>) -> GetWebhookEventOperation {
        GetWebhookEventOperation(self.clone())
    }
    /// Bind the listWebhookEvents query to this client.
    pub fn list_webhook_events(self: &Arc<Self>) -> ListWebhookEventsOperation {
        ListWebhookEventsOperation(self.clone())
    }
    /// Bind the listWebhookEventAttempts query to this client.
    pub fn list_webhook_event_attempts(self: &Arc<Self>) -> ListWebhookEventAttemptsOperation {
        ListWebhookEventAttemptsOperation(self.clone())
    }
    /// Bind the getInbox query to this client.
    pub fn get_inbox(self: &Arc<Self>) -> GetInboxOperation {
        GetInboxOperation(self.clone())
    }
    /// Bind the listInboxes query to this client.
    pub fn list_inboxes(self: &Arc<Self>) -> ListInboxesOperation {
        ListInboxesOperation(self.clone())
    }
    /// Bind the getInboxThread query to this client.
    pub fn get_inbox_thread(self: &Arc<Self>) -> GetInboxThreadOperation {
        GetInboxThreadOperation(self.clone())
    }
    /// Bind the listInboxLabels query to this client.
    pub fn list_inbox_labels(self: &Arc<Self>) -> ListInboxLabelsOperation {
        ListInboxLabelsOperation(self.clone())
    }
    /// Bind the getInboxAgent query to this client.
    pub fn get_inbox_agent(self: &Arc<Self>) -> GetInboxAgentOperation {
        GetInboxAgentOperation(self.clone())
    }
    /// Bind the getAutomation query to this client.
    pub fn get_automation(self: &Arc<Self>) -> GetAutomationOperation {
        GetAutomationOperation(self.clone())
    }
    /// Bind the listAutomations query to this client.
    pub fn list_automations(self: &Arc<Self>) -> ListAutomationsOperation {
        ListAutomationsOperation(self.clone())
    }
    /// Bind the getAutomationRun query to this client.
    pub fn get_automation_run(self: &Arc<Self>) -> GetAutomationRunOperation {
        GetAutomationRunOperation(self.clone())
    }
    /// Bind the listAutomationRuns query to this client.
    pub fn list_automation_runs(self: &Arc<Self>) -> ListAutomationRunsOperation {
        ListAutomationRunsOperation(self.clone())
    }
    /// Bind the getContactImport query to this client.
    pub fn get_contact_import(self: &Arc<Self>) -> GetContactImportOperation {
        GetContactImportOperation(self.clone())
    }
    /// Bind the listContactImports query to this client.
    pub fn list_contact_imports(self: &Arc<Self>) -> ListContactImportsOperation {
        ListContactImportsOperation(self.clone())
    }
    /// Bind the listContactSegments query to this client.
    pub fn list_contact_segments(self: &Arc<Self>) -> ListContactSegmentsOperation {
        ListContactSegmentsOperation(self.clone())
    }
    /// Bind the listSegmentContacts query to this client.
    pub fn list_segment_contacts(self: &Arc<Self>) -> ListSegmentContactsOperation {
        ListSegmentContactsOperation(self.clone())
    }
    /// Bind the getContactTopics query to this client.
    pub fn get_contact_topics(self: &Arc<Self>) -> GetContactTopicsOperation {
        GetContactTopicsOperation(self.clone())
    }
    /// Bind the getSuppression query to this client.
    pub fn get_suppression(self: &Arc<Self>) -> GetSuppressionOperation {
        GetSuppressionOperation(self.clone())
    }
    /// Bind the listSuppressions query to this client.
    pub fn list_suppressions(self: &Arc<Self>) -> ListSuppressionsOperation {
        ListSuppressionsOperation(self.clone())
    }
    /// Bind the getReceivedEmail query to this client.
    pub fn get_received_email(self: &Arc<Self>) -> GetReceivedEmailOperation {
        GetReceivedEmailOperation(self.clone())
    }
    /// Bind the listReceivedEmails query to this client.
    pub fn list_received_emails(self: &Arc<Self>) -> ListReceivedEmailsOperation {
        ListReceivedEmailsOperation(self.clone())
    }
    /// Bind the getEmailAttachment query to this client.
    pub fn get_email_attachment(self: &Arc<Self>) -> GetEmailAttachmentOperation {
        GetEmailAttachmentOperation(self.clone())
    }
    /// Bind the listEmailAttachments query to this client.
    pub fn list_email_attachments(self: &Arc<Self>) -> ListEmailAttachmentsOperation {
        ListEmailAttachmentsOperation(self.clone())
    }
    /// Bind the getReceivedEmailAttachment query to this client.
    pub fn get_received_email_attachment(self: &Arc<Self>) -> GetReceivedEmailAttachmentOperation {
        GetReceivedEmailAttachmentOperation(self.clone())
    }
    /// Bind the listReceivedEmailAttachments query to this client.
    pub fn list_received_email_attachments(
        self: &Arc<Self>,
    ) -> ListReceivedEmailAttachmentsOperation {
        ListReceivedEmailAttachmentsOperation(self.clone())
    }
    /// Bind the getDomainClaim query to this client.
    pub fn get_domain_claim(self: &Arc<Self>) -> GetDomainClaimOperation {
        GetDomainClaimOperation(self.clone())
    }
    /// Bind the listInboxThreads query to this client.
    pub fn list_inbox_threads(self: &Arc<Self>) -> ListInboxThreadsOperation {
        ListInboxThreadsOperation(self.clone())
    }
    /// Bind the searchInboxThreads query to this client.
    pub fn search_inbox_threads(self: &Arc<Self>) -> SearchInboxThreadsOperation {
        SearchInboxThreadsOperation(self.clone())
    }
    /// Bind the listInboxThreadEmails query to this client.
    pub fn list_inbox_thread_emails(self: &Arc<Self>) -> ListInboxThreadEmailsOperation {
        ListInboxThreadEmailsOperation(self.clone())
    }
    /// Bind the getInboxThreadEmail query to this client.
    pub fn get_inbox_thread_email(self: &Arc<Self>) -> GetInboxThreadEmailOperation {
        GetInboxThreadEmailOperation(self.clone())
    }
    /// Bind the listInboxDrafts query to this client.
    pub fn list_inbox_drafts(self: &Arc<Self>) -> ListInboxDraftsOperation {
        ListInboxDraftsOperation(self.clone())
    }
    /// Bind the getInboxDraft query to this client.
    pub fn get_inbox_draft(self: &Arc<Self>) -> GetInboxDraftOperation {
        GetInboxDraftOperation(self.clone())
    }
    /// Bind the listBroadcastRecipients query to this client.
    pub fn list_broadcast_recipients(self: &Arc<Self>) -> ListBroadcastRecipientsOperation {
        ListBroadcastRecipientsOperation(self.clone())
    }
    /// Bind the getContactProperty query to this client.
    pub fn get_contact_property(self: &Arc<Self>) -> GetContactPropertyOperation {
        GetContactPropertyOperation(self.clone())
    }
    /// Bind the listContactProperties query to this client.
    pub fn list_contact_properties(self: &Arc<Self>) -> ListContactPropertiesOperation {
        ListContactPropertiesOperation(self.clone())
    }
    /// Bind the getEvent query to this client.
    pub fn get_event(self: &Arc<Self>) -> GetEventOperation {
        GetEventOperation(self.clone())
    }
    /// Bind the listEvents query to this client.
    pub fn list_events(self: &Arc<Self>) -> ListEventsOperation {
        ListEventsOperation(self.clone())
    }
    /// Bind the getUsage query to this client.
    pub fn get_usage(self: &Arc<Self>) -> GetUsageOperation {
        GetUsageOperation(self.clone())
    }
    /// Bind the getEmailMetrics query to this client.
    pub fn get_email_metrics(self: &Arc<Self>) -> GetEmailMetricsOperation {
        GetEmailMetricsOperation(self.clone())
    }
    /// Bind the deleteContact mutation to this client.
    pub fn delete_contact(self: &Arc<Self>) -> DeleteContactOperation {
        DeleteContactOperation(self.clone())
    }
    /// Bind the deleteDomain mutation to this client.
    pub fn delete_domain(self: &Arc<Self>) -> DeleteDomainOperation {
        DeleteDomainOperation(self.clone())
    }
    /// Bind the deleteTopic mutation to this client.
    pub fn delete_topic(self: &Arc<Self>) -> DeleteTopicOperation {
        DeleteTopicOperation(self.clone())
    }
    /// Bind the deleteSegment mutation to this client.
    pub fn delete_segment(self: &Arc<Self>) -> DeleteSegmentOperation {
        DeleteSegmentOperation(self.clone())
    }
    /// Bind the deleteContactProperty mutation to this client.
    pub fn delete_contact_property(self: &Arc<Self>) -> DeleteContactPropertyOperation {
        DeleteContactPropertyOperation(self.clone())
    }
    /// Bind the deleteBroadcast mutation to this client.
    pub fn delete_broadcast(self: &Arc<Self>) -> DeleteBroadcastOperation {
        DeleteBroadcastOperation(self.clone())
    }
    /// Bind the deleteTemplate mutation to this client.
    pub fn delete_template(self: &Arc<Self>) -> DeleteTemplateOperation {
        DeleteTemplateOperation(self.clone())
    }
    /// Bind the deleteSuppression mutation to this client.
    pub fn delete_suppression(self: &Arc<Self>) -> DeleteSuppressionOperation {
        DeleteSuppressionOperation(self.clone())
    }
    /// Bind the deleteWebhook mutation to this client.
    pub fn delete_webhook(self: &Arc<Self>) -> DeleteWebhookOperation {
        DeleteWebhookOperation(self.clone())
    }
    /// Bind the deleteEvent mutation to this client.
    pub fn delete_event(self: &Arc<Self>) -> DeleteEventOperation {
        DeleteEventOperation(self.clone())
    }
    /// Bind the deleteAutomation mutation to this client.
    pub fn delete_automation(self: &Arc<Self>) -> DeleteAutomationOperation {
        DeleteAutomationOperation(self.clone())
    }
    /// Bind the deleteInbox mutation to this client.
    pub fn delete_inbox(self: &Arc<Self>) -> DeleteInboxOperation {
        DeleteInboxOperation(self.clone())
    }
    /// Bind the deleteInboxLabel mutation to this client.
    pub fn delete_inbox_label(self: &Arc<Self>) -> DeleteInboxLabelOperation {
        DeleteInboxLabelOperation(self.clone())
    }
    /// Bind the deleteInboxThread mutation to this client.
    pub fn delete_inbox_thread(self: &Arc<Self>) -> DeleteInboxThreadOperation {
        DeleteInboxThreadOperation(self.clone())
    }
    /// Bind the deleteInboxDraft mutation to this client.
    pub fn delete_inbox_draft(self: &Arc<Self>) -> DeleteInboxDraftOperation {
        DeleteInboxDraftOperation(self.clone())
    }
    /// Bind stopAutomation to this client.
    pub fn stop_automation(self: &Arc<Self>) -> StopAutomationOperation {
        StopAutomationOperation(self.clone())
    }
    /// Bind publishTemplate to this client.
    pub fn publish_template(self: &Arc<Self>) -> PublishTemplateOperation {
        PublishTemplateOperation(self.clone())
    }
    /// Bind cancelBroadcast to this client.
    pub fn cancel_broadcast(self: &Arc<Self>) -> CancelBroadcastOperation {
        CancelBroadcastOperation(self.clone())
    }
    /// Bind verifyDomain to this client.
    pub fn verify_domain(self: &Arc<Self>) -> VerifyDomainOperation {
        VerifyDomainOperation(self.clone())
    }
    /// Bind cancelScheduledEmail to this client.
    pub fn cancel_scheduled_email(self: &Arc<Self>) -> CancelScheduledEmailOperation {
        CancelScheduledEmailOperation(self.clone())
    }
    /// Bind verifyDomainClaim to this client.
    pub fn verify_domain_claim(self: &Arc<Self>) -> VerifyDomainClaimOperation {
        VerifyDomainClaimOperation(self.clone())
    }
    /// Bind addContactToSegment to this client.
    pub fn add_contact_to_segment(self: &Arc<Self>) -> AddContactToSegmentOperation {
        AddContactToSegmentOperation(self.clone())
    }
    /// Bind removeContactFromSegment to this client.
    pub fn remove_contact_from_segment(self: &Arc<Self>) -> RemoveContactFromSegmentOperation {
        RemoveContactFromSegmentOperation(self.clone())
    }
    /// Bind updateContact to this client.
    pub fn update_contact(self: &Arc<Self>) -> UpdateContactOperation {
        UpdateContactOperation(self.clone())
    }
    /// Bind updateDomain to this client.
    pub fn update_domain(self: &Arc<Self>) -> UpdateDomainOperation {
        UpdateDomainOperation(self.clone())
    }
    /// Bind updateSegment to this client.
    pub fn update_segment(self: &Arc<Self>) -> UpdateSegmentOperation {
        UpdateSegmentOperation(self.clone())
    }
    /// Bind updateTopic to this client.
    pub fn update_topic(self: &Arc<Self>) -> UpdateTopicOperation {
        UpdateTopicOperation(self.clone())
    }
    /// Bind updateInboxLabel to this client.
    pub fn update_inbox_label(self: &Arc<Self>) -> UpdateInboxLabelOperation {
        UpdateInboxLabelOperation(self.clone())
    }
    /// Bind updateInbox to this client.
    pub fn update_inbox(self: &Arc<Self>) -> UpdateInboxOperation {
        UpdateInboxOperation(self.clone())
    }
    /// Bind updateInboxThread to this client.
    pub fn update_inbox_thread(self: &Arc<Self>) -> UpdateInboxThreadOperation {
        UpdateInboxThreadOperation(self.clone())
    }
    /// Bind addInboxThreadLabels to this client.
    pub fn add_inbox_thread_labels(self: &Arc<Self>) -> AddInboxThreadLabelsOperation {
        AddInboxThreadLabelsOperation(self.clone())
    }
    /// Bind setInboxThreadLabels to this client.
    pub fn set_inbox_thread_labels(self: &Arc<Self>) -> SetInboxThreadLabelsOperation {
        SetInboxThreadLabelsOperation(self.clone())
    }
    /// Bind removeInboxThreadLabel to this client.
    pub fn remove_inbox_thread_label(self: &Arc<Self>) -> RemoveInboxThreadLabelOperation {
        RemoveInboxThreadLabelOperation(self.clone())
    }
    /// Bind updateInboxAgent to this client.
    pub fn update_inbox_agent(self: &Arc<Self>) -> UpdateInboxAgentOperation {
        UpdateInboxAgentOperation(self.clone())
    }
    /// Bind updateBroadcast to this client.
    pub fn update_broadcast(self: &Arc<Self>) -> UpdateBroadcastOperation {
        UpdateBroadcastOperation(self.clone())
    }
    /// Bind updateWebhook to this client.
    pub fn update_webhook(self: &Arc<Self>) -> UpdateWebhookOperation {
        UpdateWebhookOperation(self.clone())
    }
    /// Bind updateInboxDraft to this client.
    pub fn update_inbox_draft(self: &Arc<Self>) -> UpdateInboxDraftOperation {
        UpdateInboxDraftOperation(self.clone())
    }
    /// Bind updateEvent to this client.
    pub fn update_event(self: &Arc<Self>) -> UpdateEventOperation {
        UpdateEventOperation(self.clone())
    }
    /// Bind updateScheduledEmail to this client.
    pub fn update_scheduled_email(self: &Arc<Self>) -> UpdateScheduledEmailOperation {
        UpdateScheduledEmailOperation(self.clone())
    }
    /// Bind updateContactProperty to this client.
    pub fn update_contact_property(self: &Arc<Self>) -> UpdateContactPropertyOperation {
        UpdateContactPropertyOperation(self.clone())
    }
    /// Bind updateContactTopics to this client.
    pub fn update_contact_topics(self: &Arc<Self>) -> UpdateContactTopicsOperation {
        UpdateContactTopicsOperation(self.clone())
    }
    /// Bind sendEmail to this client.
    pub fn send_email(self: &Arc<Self>) -> SendEmailOperation {
        SendEmailOperation(self.clone())
    }
    /// Bind sendBatchEmails to this client.
    pub fn send_batch_emails(self: &Arc<Self>) -> SendBatchEmailsOperation {
        SendBatchEmailsOperation(self.clone())
    }
    /// Bind updateTemplate to this client.
    pub fn update_template(self: &Arc<Self>) -> UpdateTemplateOperation {
        UpdateTemplateOperation(self.clone())
    }
    /// Bind updateAutomation to this client.
    pub fn update_automation(self: &Arc<Self>) -> UpdateAutomationOperation {
        UpdateAutomationOperation(self.clone())
    }
    /// Bind batchRemoveSuppressions to this client.
    pub fn batch_remove_suppressions(self: &Arc<Self>) -> BatchRemoveSuppressionsOperation {
        BatchRemoveSuppressionsOperation(self.clone())
    }
    /// Bind sendEvent to this Resend client.
    pub fn send_event(self: &Arc<Self>) -> SendEventOperation {
        SendEventOperation(self.clone())
    }
    /// Bind replayWebhookEvent to this Resend client.
    pub fn replay_webhook_event(self: &Arc<Self>) -> ReplayWebhookEventOperation {
        ReplayWebhookEventOperation(self.clone())
    }
    /// Bind duplicateBroadcast to this Resend client.
    pub fn duplicate_broadcast(self: &Arc<Self>) -> DuplicateBroadcastOperation {
        DuplicateBroadcastOperation(self.clone())
    }
    /// Bind duplicateAutomation to this Resend client.
    pub fn duplicate_automation(self: &Arc<Self>) -> DuplicateAutomationOperation {
        DuplicateAutomationOperation(self.clone())
    }
    /// Bind duplicateTemplate to this Resend client.
    pub fn duplicate_template(self: &Arc<Self>) -> DuplicateTemplateOperation {
        DuplicateTemplateOperation(self.clone())
    }
    /// Bind sendBroadcast to this Resend client.
    pub fn send_broadcast(self: &Arc<Self>) -> SendBroadcastOperation {
        SendBroadcastOperation(self.clone())
    }
    /// Bind batchAddSuppressions to this Resend client.
    pub fn batch_add_suppressions(self: &Arc<Self>) -> BatchAddSuppressionsOperation {
        BatchAddSuppressionsOperation(self.clone())
    }
    /// Bind createSuppression to this Resend client.
    pub fn create_suppression(self: &Arc<Self>) -> CreateSuppressionOperation {
        CreateSuppressionOperation(self.clone())
    }
    /// Bind createInbox to this Resend client.
    pub fn create_inbox(self: &Arc<Self>) -> CreateInboxOperation {
        CreateInboxOperation(self.clone())
    }
    /// Bind createContact to this Resend client.
    pub fn create_contact(self: &Arc<Self>) -> CreateContactOperation {
        CreateContactOperation(self.clone())
    }
    /// Bind createDomain to this Resend client.
    pub fn create_domain(self: &Arc<Self>) -> CreateDomainOperation {
        CreateDomainOperation(self.clone())
    }
    /// Bind createDomainClaim to this Resend client.
    pub fn create_domain_claim(self: &Arc<Self>) -> CreateDomainClaimOperation {
        CreateDomainClaimOperation(self.clone())
    }
    /// Bind createInboxLabel to this Resend client.
    pub fn create_inbox_label(self: &Arc<Self>) -> CreateInboxLabelOperation {
        CreateInboxLabelOperation(self.clone())
    }
    /// Bind createSegment to this Resend client.
    pub fn create_segment(self: &Arc<Self>) -> CreateSegmentOperation {
        CreateSegmentOperation(self.clone())
    }
    /// Bind createTopic to this Resend client.
    pub fn create_topic(self: &Arc<Self>) -> CreateTopicOperation {
        CreateTopicOperation(self.clone())
    }
    /// Bind createContactProperty to this Resend client.
    pub fn create_contact_property(self: &Arc<Self>) -> CreateContactPropertyOperation {
        CreateContactPropertyOperation(self.clone())
    }
    /// Bind createWebhook to this Resend client.
    pub fn create_webhook(self: &Arc<Self>) -> CreateWebhookOperation {
        CreateWebhookOperation(self.clone())
    }
    /// Bind createEvent to this Resend client.
    pub fn create_event(self: &Arc<Self>) -> CreateEventOperation {
        CreateEventOperation(self.clone())
    }
    /// Bind createBroadcast to this Resend client.
    pub fn create_broadcast(self: &Arc<Self>) -> CreateBroadcastOperation {
        CreateBroadcastOperation(self.clone())
    }
    /// Bind createTemplate to this Resend client.
    pub fn create_template(self: &Arc<Self>) -> CreateTemplateOperation {
        CreateTemplateOperation(self.clone())
    }
    /// Bind createAutomation to this Resend client.
    pub fn create_automation(self: &Arc<Self>) -> CreateAutomationOperation {
        CreateAutomationOperation(self.clone())
    }
    /// Bind replyInboxThreadEmail to this client.
    pub fn reply_inbox_thread_email(self: &Arc<Self>) -> ReplyInboxThreadEmailOperation {
        ReplyInboxThreadEmailOperation(self.clone())
    }
    /// Bind forwardInboxThreadEmail to this client.
    pub fn forward_inbox_thread_email(self: &Arc<Self>) -> ForwardInboxThreadEmailOperation {
        ForwardInboxThreadEmailOperation(self.clone())
    }
    /// Bind createInboxDraft to this client.
    pub fn create_inbox_draft(self: &Arc<Self>) -> CreateInboxDraftOperation {
        CreateInboxDraftOperation(self.clone())
    }
    /// Bind sendInboxDraft to this client.
    pub fn send_inbox_draft(self: &Arc<Self>) -> SendInboxDraftOperation {
        SendInboxDraftOperation(self.clone())
    }
    /// Bind the getLog query to this client.
    pub fn get_log(self: &Arc<Self>) -> GetLogOperation {
        GetLogOperation(self.clone())
    }
    /// Bind the listLogs query to this client.
    pub fn list_logs(self: &Arc<Self>) -> ListLogsOperation {
        ListLogsOperation(self.clone())
    }
    /// Bind the listBroadcastClickedLinks query to this client.
    pub fn list_broadcast_clicked_links(self: &Arc<Self>) -> ListBroadcastClickedLinksOperation {
        ListBroadcastClickedLinksOperation(self.clone())
    }
    fn delete<Output: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        path: &str,
        decode: impl FnOnce(&provider_fields::ProviderFields) -> Option<Output>,
    ) -> sdk::MutationAttempt<Output> {
        self.mutate_resource(call, operation, path, "DELETE", "deleted", decode)
    }

    fn mutate_resource<Output: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        path: &str,
        method: &str,
        success_branch: &str,
        decode: impl FnOnce(&provider_fields::ProviderFields) -> Option<Output>,
    ) -> sdk::MutationAttempt<Output> {
        self.finish_mutation(
            operation,
            self.resource_response(call, method, path, None, None),
            success_branch,
            true,
            decode,
        )
    }

    fn update_resource<Output: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        path: &str,
        method: &str,
        fields: serde_json::Value,
        decode: impl FnOnce(&provider_fields::ProviderFields) -> Option<Output>,
    ) -> sdk::MutationAttempt<Output> {
        let response = self.resource_response(
            call,
            method,
            path,
            Some(fields.to_string().into_bytes()),
            None,
        );
        self.finish_mutation(operation, response, "updated", true, decode)
    }

    fn finish_mutation<Output: Default>(
        &self,
        operation: &str,
        response: Result<sdk::providerhttp::ProviderHttpResponse, ResourceRequestFailure>,
        success_branch: &str,
        has_not_found_branch: bool,
        decode: impl FnOnce(&provider_fields::ProviderFields) -> Option<Output>,
    ) -> sdk::MutationAttempt<Output> {
        let mut response = match response {
            Ok(response) => response,
            Err(ResourceRequestFailure::Authentication) => {
                return mutation_failure(
                    operation,
                    "defect",
                    FailureKind::Authentication,
                    "connection credentials or request are invalid",
                );
            }
            Err(ResourceRequestFailure::Retry(kind, message, delay)) => {
                return mutation_retry(operation, kind, message, delay);
            }
        };
        let status = response.status();
        if !matches!(status, 200..=202) {
            if matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422)
                && read_bounded_body(&mut response, self.max_response_bytes)
                    .ok()
                    .and_then(|body| {
                        serde_json::from_slice::<provider_fields::ProviderFields>(&body).ok()
                    })
                    .is_some_and(|fields| {
                        fields
                            .value_or_default::<String>("name")
                            .is_some_and(|name| !name.is_empty())
                            && fields
                                .value_or_default::<String>("id")
                                .is_some_and(|id| id.is_empty())
                    })
            {
                if status == 404 && has_not_found_branch {
                    return mutation_failure(
                        operation,
                        "notFound",
                        FailureKind::NotFound,
                        "provider resource was not found",
                    );
                }
                return mutation_failure(
                    operation,
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    &format!("provider rejected the request with HTTP {status}"),
                );
            }
            return mutation_retry(
                operation,
                FailureKind::Availability,
                &format!("provider answered HTTP {status}, so the outcome is unknown"),
                0.0,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(bytes) => bytes,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return mutation_retry(
                    operation,
                    FailureKind::ResponseTooLarge,
                    "provider response exceeded the configured limit",
                    0.0,
                );
            }
            Err(_) => {
                return mutation_retry(
                    operation,
                    FailureKind::Availability,
                    "provider response was interrupted",
                    0.0,
                );
            }
        };
        match serde_json::from_str(&String::from_utf8_lossy(&body))
            .ok()
            .as_ref()
            .and_then(decode)
        {
            Some(value) => {
                sdk::MutationAttempt::branch(success_branch, value, Receipt::default(), None)
            }
            None => mutation_retry(
                operation,
                FailureKind::Protocol,
                "provider response is incomplete or malformed",
                0.0,
            ),
        }
    }
    fn read<Output: Default>(
        &self,
        call: &Call<'_>,
        definition: &sdk::QueryDefinition,
        path: &str,
        success: &str,
        decode: impl FnOnce(&provider_fields::ProviderFields) -> Option<Output>,
    ) -> QueryAttempt<Output> {
        let operation = definition.operation.operation_id.as_str();
        let mut response = match self.resource_response(call, "GET", path, None, None) {
            Ok(response) => response,
            Err(ResourceRequestFailure::Authentication) => {
                return failed(
                    operation,
                    "defect",
                    FailureKind::Authentication,
                    "connection credentials or request are invalid",
                );
            }
            Err(ResourceRequestFailure::Retry(kind, message, delay)) => {
                return retry(operation, kind, message, delay);
            }
        };
        let status = response.status();
        if status == 404
            && definition
                .branches
                .iter()
                .flatten()
                .any(|branch| branch.id == "notFound")
        {
            return failed(
                operation,
                "notFound",
                FailureKind::NotFound,
                "provider resource was not found",
            );
        }
        if status != 200 {
            return failed(
                operation,
                "providerRejected",
                FailureKind::ProviderRejection,
                &format!("provider rejected the request with HTTP {status}"),
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    operation,
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "provider response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    operation,
                    FailureKind::Availability,
                    "provider response was interrupted",
                    0.0,
                );
            }
        };
        let fields = serde_json::from_str(&String::from_utf8_lossy(&body)).ok();
        match fields.as_ref().and_then(decode) {
            Some(value) => QueryAttempt::branch(success, value, Receipt::default(), None),
            None => failed(
                operation,
                "invalidResponse",
                FailureKind::Protocol,
                "provider response is incomplete or malformed",
            ),
        }
    }
    fn prepare_resource_request(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
        body: Option<Vec<u8>>,
        provider_key: Option<&str>,
    ) -> Result<ProviderHttpRequest, ResourceRequestFailure> {
        use ResourceRequestFailure::{Authentication, Retry};
        let credentials = match self.credentials.resolve(call) {
            Ok(material)
                if !material.api_key.reveal().trim().is_empty()
                    && is_header_safe_credential(material.api_key.reveal()) =>
            {
                material
            }
            Err(error) if !terminal_credential(&error) => {
                return Err(Retry(
                    FailureKind::Availability,
                    "connection credentials are temporarily unavailable",
                    0.0,
                ));
            }
            _ => return Err(Authentication),
        };
        let mut request = ProviderHttpRequest::new(method, format!("{}{path}", self.base_url))
            .header(
                "Authorization",
                format!("Bearer {}", credentials.api_key.reveal()),
            )
            .header("Accept", "application/json")
            .header("User-Agent", "superdurable-resend/0.1");
        if let Some(key) = provider_key {
            request = request.header("Idempotency-Key", key);
        }
        if let Some(body) = body {
            request = request
                .header("Content-Type", "application/json")
                .body(body);
        }
        Ok(request)
    }

    fn limited_write<Output: Default>(
        &self,
        call: &Call<'_>,
        definition: &sdk::MutationDefinition,
        request: (String, Option<Vec<u8>>),
        success_branch: &str,
        read_back: impl Fn() -> Result<(), ()>,
        decode: impl FnOnce(&provider_fields::ProviderFields) -> Option<Output>,
    ) -> sdk::MutationAttempt<Output> {
        use sdk::singledispatch::{DecisionKind, Fence};
        let operation = definition.operation.operation_id.as_str();
        let retry = |message| mutation_retry(operation, FailureKind::Availability, message, 0.0);
        let uncertain = || {
            sdk::MutationAttempt::uncertain(
                Output::default(),
                Failure::new(
                    FailureKind::Transport,
                    "resend",
                    operation,
                    "send cap reached without a request-unique confirmation",
                ),
                Receipt::default(),
            )
        };
        let Ok(fence) = Fence::new_requiring_object_checkpoint(
            call,
            definition.step_defaults.execute_method_timeout,
            call.max_sends(),
        ) else {
            return mutation_failure(
                operation,
                "defect",
                FailureKind::LocalDefect,
                "dispatch fence is unavailable",
            );
        };
        let decision = fence.decide();
        if matches!(
            decision.kind,
            DecisionKind::ReadBackRequired | DecisionKind::ReadBackThenResendAllowed
        ) && read_back().is_err()
        {
            return retry("provider read-back is temporarily unavailable");
        }
        match decision.kind {
            DecisionKind::FailClosed => return retry("create checkpoint cannot be trusted"),
            DecisionKind::ReadBackRequired => return uncertain(),
            _ => {}
        }
        let request = match self.prepare_resource_request(call, "POST", &request.0, request.1, None)
        {
            Ok(request) => request,
            Err(_) if decision.prior_send_upper_bound > 0 => {
                return retry("connection unavailable after a possible create");
            }
            Err(_) => {
                if fence.record_not_sent().is_err() {
                    return retry("no-send checkpoint unavailable");
                }
                return mutation_failure(
                    operation,
                    "defect",
                    FailureKind::Authentication,
                    "connection credentials or request are invalid",
                );
            }
        };
        let response = fence.dispatch(|deadline| {
            let mut response = self.http.send_traced_before(&request, deadline).ok()?;
            let status = response.status();
            let retry_after = parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            let body = read_bounded_body(&mut response, self.max_response_bytes).ok();
            Some((status, retry_after, body))
        });
        let (status, retry_after, content) = match response {
            Err(_) => return retry("create dispatch did not start"),
            Ok(response) => response.unwrap_or((0, 0.0, None)),
        };
        if matches!(status, 429 | 503) {
            if fence.record_can_resend().is_err() {
                return retry("retry checkpoint unavailable");
            }
            let kind = if status == 429 {
                FailureKind::RateLimit
            } else {
                FailureKind::Availability
            };
            return mutation_retry(
                operation,
                kind,
                "provider did not process create",
                retry_after,
            );
        }
        if let Some(fields) = content.as_deref().and_then(|bytes| {
            serde_json::from_str::<provider_fields::ProviderFields>(&String::from_utf8_lossy(bytes))
                .ok()
        }) {
            if matches!(status, 200..=202) {
                if let Some(output) = decode(&fields) {
                    return sdk::MutationAttempt::branch(
                        success_branch,
                        output,
                        Receipt::default(),
                        None,
                    );
                }
            } else if decision.prior_send_upper_bound == 0
                && matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422)
                && fields
                    .value_or_default::<String>("name")
                    .is_some_and(|name| !name.is_empty())
                && fields
                    .value_or_default::<String>("id")
                    .is_some_and(|id| id.is_empty())
            {
                if fence.record_can_resend().is_err() {
                    return retry("refusal checkpoint unavailable");
                }
                if status == 404
                    && definition
                        .branches
                        .iter()
                        .flatten()
                        .any(|b| b.id == "notFound")
                {
                    return mutation_failure(
                        operation,
                        "notFound",
                        FailureKind::NotFound,
                        "provider resource was not found",
                    );
                }
                return mutation_failure(
                    operation,
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    &format!("provider rejected the request with HTTP {status}"),
                );
            }
        }
        let delay = if status == 408 || status >= 500 || content.is_none() {
            retry_after
        } else {
            0.0
        };
        if decision.prior_send_upper_bound + 1 >= call.max_sends() {
            return if read_back().is_err() {
                mutation_retry(
                    operation,
                    FailureKind::Availability,
                    "provider read-back is unavailable",
                    delay,
                )
            } else {
                uncertain()
            };
        }
        mutation_retry(
            operation,
            FailureKind::Availability,
            "create outcome is unknown",
            delay,
        )
    }

    fn lookup_resource<Output>(
        &self,
        call: &Call<'_>,
        path: &str,
        decode: impl FnOnce(&provider_fields::ProviderFields) -> Option<Output>,
    ) -> Result<Option<Output>, ()> {
        self.lookup_document(call, path, false, decode)
    }

    fn lookup_detail<Output>(
        &self,
        call: &Call<'_>,
        collection: &str,
        id: &str,
        decode: impl FnOnce(&provider_fields::ProviderFields) -> Option<Output>,
    ) -> Result<Output, ()> {
        let path = format!(
            "{collection}/{}",
            crate::queries::escape_component(id, false)
        );
        self.lookup_document(call, &path, true, decode)?.ok_or(())
    }

    fn lookup_document<Output>(
        &self,
        call: &Call<'_>,
        path: &str,
        allow_null_detail: bool,
        decode: impl FnOnce(&provider_fields::ProviderFields) -> Option<Output>,
    ) -> Result<Option<Output>, ()> {
        let mut response = self
            .resource_response(call, "GET", path, None, None)
            .map_err(|_| ())?;
        match response.status() {
            404 => Ok(None),
            200 => {
                let bytes =
                    read_bounded_body(&mut response, self.max_response_bytes).map_err(|_| ())?;
                let document = String::from_utf8_lossy(&bytes);
                let fields = match serde_json::from_str::<Option<provider_fields::ProviderFields>>(
                    &document,
                )
                .map_err(|_| ())?
                {
                    Some(fields) => fields,
                    None if allow_null_detail => provider_fields::ProviderFields::default(),
                    None => return Err(()),
                };
                decode(&fields).map(Some).ok_or(())
            }
            _ => Err(()),
        }
    }
    fn resource_response(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
        body: Option<Vec<u8>>,
        provider_key: Option<&str>,
    ) -> Result<sdk::providerhttp::ProviderHttpResponse, ResourceRequestFailure> {
        use ResourceRequestFailure::Retry;
        let request = self.prepare_resource_request(call, method, path, body, provider_key)?;
        let response = self
            .http
            .send_traced(&request)
            .map_err(|_| Retry(FailureKind::Availability, "provider request failed", 0.0))?;
        let status = response.status();
        if matches!(status, 408 | 429 | 500..) {
            let delay = parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            if status == 429 {
                return Err(Retry(
                    FailureKind::RateLimit,
                    "provider rate limited the request",
                    delay,
                ));
            }
            return Err(Retry(
                FailureKind::Availability,
                "provider is temporarily unavailable",
                delay,
            ));
        }
        Ok(response)
    }
}

enum ResourceRequestFailure {
    Authentication,
    Retry(FailureKind, &'static str, f64),
}

fn terminal_credential(error: &CredentialError) -> bool {
    if sdk::is_reauthorization_required(error.as_ref()) {
        return true;
    }
    let mut cause = Some(error.as_ref() as &(dyn std::error::Error + 'static));
    for _ in 0..32 {
        let Some(current) = cause else {
            break;
        };
        match current.downcast_ref::<ProjectConfigError>() {
            Some(
                ProjectConfigError::ObjectNotFound
                | ProjectConfigError::BrokerRejected(_)
                | ProjectConfigError::ConnectionNotSelected,
            ) => return true,
            Some(ProjectConfigError::Invalid(reason))
                if matches!(
                    reason.as_str(),
                    "project credential decoding failed"
                        | "shared project credential decoding failed"
                ) =>
            {
                return true;
            }
            _ => cause = current.source(),
        }
    }
    false
}

fn failed<Output: Default>(
    operation: &str,
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<Output> {
    QueryAttempt::branch(
        branch,
        Output::default(),
        Receipt::default(),
        Some(Failure::new(kind, "resend", operation, message)),
    )
}
fn retry<Output>(
    operation: &str,
    kind: FailureKind,
    message: &str,
    delay: f64,
) -> QueryAttempt<Output> {
    QueryAttempt::retry(Failure::new(kind, "resend", operation, message), delay)
}

fn mutation_failure<Output: Default>(
    operation: &str,
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> sdk::MutationAttempt<Output> {
    sdk::MutationAttempt::branch(
        branch,
        Output::default(),
        Receipt::default(),
        Some(Failure::new(kind, "resend", operation, message)),
    )
}
fn mutation_retry<Output>(
    operation: &str,
    kind: FailureKind,
    message: &str,
    delay: f64,
) -> sdk::MutationAttempt<Output> {
    sdk::MutationAttempt::retry(Failure::new(kind, "resend", operation, message), delay)
}
