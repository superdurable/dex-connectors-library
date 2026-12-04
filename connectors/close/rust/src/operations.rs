// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions as definitions, models::*, responses};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};
/// List one page of leads.
pub struct ListLeadsOperation(pub(crate) Arc<Client>);
impl Query for ListLeadsOperation {
    type Input = ListLeadsInput;
    type Output = LeadPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListLeads::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "listLeads",
            responses::page_path("/lead/", None, input.skip, input.limit, 100),
            "listed",
            |body| {
                responses::page(body, responses::lead, |leads, has_more| LeadPage {
                    leads,
                    has_more,
                })
            },
        )
    }
}
/// Bind the ListLeads query and its branch targets to the named Close connection.
pub fn new_list_leads_step<I>(
    config: QueryStepConfig<I, ListLeadsOperation>,
) -> Result<QueryStep<I, ListLeadsOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// Read one Close lead by ID.
pub struct GetLeadOperation(pub(crate) Arc<Client>);
impl Query for GetLeadOperation {
    type Input = GetLeadInput;
    type Output = Lead;
    fn definition(&self) -> QueryDefinition {
        definitions::GetLead::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "getLead",
            responses::detail_path("/lead/", &input.lead_id, "lead_"),
            "found",
            |body| responses::record(body, responses::lead_detail),
        )
    }
}
/// Bind the GetLead query and its branch targets to the named Close connection.
pub fn new_get_lead_step<I>(
    config: QueryStepConfig<I, GetLeadOperation>,
) -> Result<QueryStep<I, GetLeadOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// List one page of contacts.
pub struct ListContactsOperation(pub(crate) Arc<Client>);
impl Query for ListContactsOperation {
    type Input = ListContactsInput;
    type Output = ContactPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListContacts::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "listContacts",
            responses::page_path(
                "/contact/",
                Some(&input.lead_id),
                input.skip,
                input.limit,
                100,
            ),
            "listed",
            |body| {
                responses::page(body, responses::contact, |contacts, has_more| ContactPage {
                    contacts,
                    has_more,
                })
            },
        )
    }
}
/// Bind the ListContacts query and its branch targets to the named Close connection.
pub fn new_list_contacts_step<I>(
    config: QueryStepConfig<I, ListContactsOperation>,
) -> Result<QueryStep<I, ListContactsOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// Read one Close contact by ID.
pub struct GetContactOperation(pub(crate) Arc<Client>);
impl Query for GetContactOperation {
    type Input = GetContactInput;
    type Output = Contact;
    fn definition(&self) -> QueryDefinition {
        definitions::GetContact::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "getContact",
            responses::detail_path("/contact/", &input.contact_id, "cont_"),
            "found",
            |body| responses::record(body, responses::contact),
        )
    }
}
/// Bind the GetContact query and its branch targets to the named Close connection.
pub fn new_get_contact_step<I>(
    config: QueryStepConfig<I, GetContactOperation>,
) -> Result<QueryStep<I, GetContactOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// List one page of opportunities.
pub struct ListOpportunitiesOperation(pub(crate) Arc<Client>);
impl Query for ListOpportunitiesOperation {
    type Input = ListOpportunitiesInput;
    type Output = OpportunityPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListOpportunities::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "listOpportunities",
            responses::page_path(
                "/opportunity/",
                Some(&input.lead_id),
                input.skip,
                input.limit,
                250,
            ),
            "listed",
            |body| {
                responses::page(body, responses::opportunity, |opportunities, has_more| {
                    OpportunityPage {
                        opportunities,
                        has_more,
                    }
                })
            },
        )
    }
}
/// Bind the ListOpportunities query and its branch targets to the named Close connection.
pub fn new_list_opportunities_step<I>(
    config: QueryStepConfig<I, ListOpportunitiesOperation>,
) -> Result<QueryStep<I, ListOpportunitiesOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// Read one Close opportunity by ID.
pub struct GetOpportunityOperation(pub(crate) Arc<Client>);
impl Query for GetOpportunityOperation {
    type Input = GetOpportunityInput;
    type Output = Opportunity;
    fn definition(&self) -> QueryDefinition {
        definitions::GetOpportunity::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "getOpportunity",
            responses::detail_path("/opportunity/", &input.opportunity_id, "oppo_"),
            "found",
            |body| responses::record(body, responses::opportunity),
        )
    }
}
/// Bind the GetOpportunity query and its branch targets to the named Close connection.
pub fn new_get_opportunity_step<I>(
    config: QueryStepConfig<I, GetOpportunityOperation>,
) -> Result<QueryStep<I, GetOpportunityOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// List one page of tasks.
pub struct ListTasksOperation(pub(crate) Arc<Client>);
impl Query for ListTasksOperation {
    type Input = ListTasksInput;
    type Output = TaskPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListTasks::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "listTasks",
            responses::page_path(
                "/task/",
                Some(&input.lead_id),
                input.skip,
                input.limit,
                1000,
            ),
            "listed",
            |body| {
                responses::page(body, responses::task, |tasks, has_more| TaskPage {
                    tasks,
                    has_more,
                })
            },
        )
    }
}
/// Bind the ListTasks query and its branch targets to the named Close connection.
pub fn new_list_tasks_step<I>(
    config: QueryStepConfig<I, ListTasksOperation>,
) -> Result<QueryStep<I, ListTasksOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// Read one Close task by ID.
pub struct GetTaskOperation(pub(crate) Arc<Client>);
impl Query for GetTaskOperation {
    type Input = GetTaskInput;
    type Output = Task;
    fn definition(&self) -> QueryDefinition {
        definitions::GetTask::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "getTask",
            responses::detail_path("/task/", &input.task_id, "task_"),
            "found",
            |body| responses::record(body, responses::task),
        )
    }
}
/// Bind the GetTask query and its branch targets to the named Close connection.
pub fn new_get_task_step<I>(
    config: QueryStepConfig<I, GetTaskOperation>,
) -> Result<QueryStep<I, GetTaskOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// List one page of notes.
pub struct ListNotesOperation(pub(crate) Arc<Client>);
impl Query for ListNotesOperation {
    type Input = ListNotesInput;
    type Output = NotePage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListNotes::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "listNotes",
            responses::page_path(
                "/activity/note/",
                Some(&input.lead_id),
                input.skip,
                input.limit,
                100,
            ),
            "listed",
            |body| {
                responses::page(body, responses::note, |notes, has_more| NotePage {
                    notes,
                    has_more,
                })
            },
        )
    }
}
/// Bind the ListNotes query and its branch targets to the named Close connection.
pub fn new_list_notes_step<I>(
    config: QueryStepConfig<I, ListNotesOperation>,
) -> Result<QueryStep<I, ListNotesOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// Read one Close note by ID.
pub struct GetNoteOperation(pub(crate) Arc<Client>);
impl Query for GetNoteOperation {
    type Input = GetNoteInput;
    type Output = Note;
    fn definition(&self) -> QueryDefinition {
        definitions::GetNote::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "getNote",
            responses::detail_path("/activity/note/", &input.note_id, "acti_"),
            "found",
            |body| responses::record(body, responses::note),
        )
    }
}
/// Bind the GetNote query and its branch targets to the named Close connection.
pub fn new_get_note_step<I>(
    config: QueryStepConfig<I, GetNoteOperation>,
) -> Result<QueryStep<I, GetNoteOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// List one page of call activities.
pub struct ListCallsOperation(pub(crate) Arc<Client>);
impl Query for ListCallsOperation {
    type Input = ListCallsInput;
    type Output = CallPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListCalls::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "listCalls",
            responses::page_path(
                "/activity/call/",
                Some(&input.lead_id),
                input.skip,
                input.limit,
                100,
            ),
            "listed",
            |body| {
                responses::page(body, responses::call_activity, |calls, has_more| CallPage {
                    calls,
                    has_more,
                })
            },
        )
    }
}
/// Bind the ListCalls query and its branch targets to the named Close connection.
pub fn new_list_calls_step<I>(
    config: QueryStepConfig<I, ListCallsOperation>,
) -> Result<QueryStep<I, ListCallsOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// Read one Close call activity by ID.
pub struct GetCallOperation(pub(crate) Arc<Client>);
impl Query for GetCallOperation {
    type Input = GetCallInput;
    type Output = CallActivity;
    fn definition(&self) -> QueryDefinition {
        definitions::GetCall::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "getCall",
            responses::detail_path("/activity/call/", &input.call_id, "acti_"),
            "found",
            |body| responses::record(body, responses::call_activity),
        )
    }
}
/// Bind the GetCall query and its branch targets to the named Close connection.
pub fn new_get_call_step<I>(
    config: QueryStepConfig<I, GetCallOperation>,
) -> Result<QueryStep<I, GetCallOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// List one page of email activities.
pub struct ListEmailsOperation(pub(crate) Arc<Client>);
impl Query for ListEmailsOperation {
    type Input = ListEmailsInput;
    type Output = EmailPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListEmails::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "listEmails",
            responses::page_path(
                "/activity/email/",
                Some(&input.lead_id),
                input.skip,
                input.limit,
                100,
            ),
            "listed",
            |body| {
                responses::page(body, responses::email_activity, |emails, has_more| {
                    EmailPage { emails, has_more }
                })
            },
        )
    }
}
/// Bind the ListEmails query and its branch targets to the named Close connection.
pub fn new_list_emails_step<I>(
    config: QueryStepConfig<I, ListEmailsOperation>,
) -> Result<QueryStep<I, ListEmailsOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// Read one Close email activity by ID.
pub struct GetEmailOperation(pub(crate) Arc<Client>);
impl Query for GetEmailOperation {
    type Input = GetEmailInput;
    type Output = EmailActivity;
    fn definition(&self) -> QueryDefinition {
        definitions::GetEmail::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "getEmail",
            responses::detail_path("/activity/email/", &input.email_id, "acti_"),
            "found",
            |body| responses::record(body, responses::email_activity),
        )
    }
}
/// Bind the GetEmail query and its branch targets to the named Close connection.
pub fn new_get_email_step<I>(
    config: QueryStepConfig<I, GetEmailOperation>,
) -> Result<QueryStep<I, GetEmailOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// List one page of SMS activities.
pub struct ListSMSOperation(pub(crate) Arc<Client>);
impl Query for ListSMSOperation {
    type Input = ListSMSInput;
    type Output = SMSPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListSMS::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "listSMS",
            responses::page_path(
                "/activity/sms/",
                Some(&input.lead_id),
                input.skip,
                input.limit,
                100,
            ),
            "listed",
            |body| {
                responses::page(body, responses::sms_activity, |messages, has_more| {
                    SMSPage { messages, has_more }
                })
            },
        )
    }
}
/// Bind the ListSMS query and its branch targets to the named Close connection.
pub fn new_list_sms_step<I>(
    config: QueryStepConfig<I, ListSMSOperation>,
) -> Result<QueryStep<I, ListSMSOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// Read one Close SMS activity by ID.
pub struct GetSMSOperation(pub(crate) Arc<Client>);
impl Query for GetSMSOperation {
    type Input = GetSMSInput;
    type Output = SMSActivity;
    fn definition(&self) -> QueryDefinition {
        definitions::GetSMS::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "getSMS",
            responses::detail_path("/activity/sms/", &input.sms_id, "acti_"),
            "found",
            |body| responses::record(body, responses::sms_activity),
        )
    }
}
/// Bind the GetSMS query and its branch targets to the named Close connection.
pub fn new_get_sms_step<I>(
    config: QueryStepConfig<I, GetSMSOperation>,
) -> Result<QueryStep<I, GetSMSOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// List one page of meeting activities.
pub struct ListMeetingsOperation(pub(crate) Arc<Client>);
impl Query for ListMeetingsOperation {
    type Input = ListMeetingsInput;
    type Output = MeetingPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListMeetings::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "listMeetings",
            responses::page_path(
                "/activity/meeting/",
                Some(&input.lead_id),
                input.skip,
                input.limit,
                100,
            ),
            "listed",
            |body| {
                responses::page(body, responses::meeting_activity, |meetings, has_more| {
                    MeetingPage { meetings, has_more }
                })
            },
        )
    }
}
/// Bind the ListMeetings query and its branch targets to the named Close connection.
pub fn new_list_meetings_step<I>(
    config: QueryStepConfig<I, ListMeetingsOperation>,
) -> Result<QueryStep<I, ListMeetingsOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
/// Read one Close meeting activity by ID.
pub struct GetMeetingOperation(pub(crate) Arc<Client>);
impl Query for GetMeetingOperation {
    type Input = GetMeetingInput;
    type Output = MeetingActivity;
    fn definition(&self) -> QueryDefinition {
        definitions::GetMeeting::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "getMeeting",
            responses::detail_path("/activity/meeting/", &input.meeting_id, "acti_"),
            "found",
            |body| responses::record(body, responses::meeting_activity),
        )
    }
}
/// Bind the GetMeeting query and its branch targets to the named Close connection.
pub fn new_get_meeting_step<I>(
    config: QueryStepConfig<I, GetMeetingOperation>,
) -> Result<QueryStep<I, GetMeetingOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    QueryStep::new(config)
}
impl Client {
    fn read<T: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        path: Option<String>,
        happy: &str,
        decode: impl FnOnce(&[u8]) -> Option<T>,
    ) -> QueryAttempt<T> {
        let branch = |name, kind, message| {
            QueryAttempt::branch(
                name,
                T::default(),
                Receipt::default(),
                Some(Failure::new(kind, "close", operation, message)),
            )
        };
        let retry = |kind, message, delay| {
            QueryAttempt::retry(Failure::new(kind, "close", operation, message), delay)
        };
        let Some(path) = path else {
            return branch("defect", FailureKind::Validation, "Invalid Close filters");
        };
        let mut response = match self.send(call, "GET", &path, None) {
            Ok(response) => response,
            Err(FailureKind::Authentication) => {
                return branch(
                    "defect",
                    FailureKind::Authentication,
                    "connection credentials are unavailable",
                );
            }
            Err(_) => return retry(FailureKind::Availability, "provider request failed", 0.0),
        };
        let status = response.status();
        if status == 429 || status == 408 || status == 409 || status >= 500 {
            let delay = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            return retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                if status == 429 {
                    "provider rate limit"
                } else {
                    "provider temporarily unavailable"
                },
                delay,
            );
        }
        if status == 404 && happy == "found" {
            return branch(
                "notFound",
                FailureKind::NotFound,
                "provider resource was not found",
            );
        }
        if status == 401 {
            return branch(
                "providerRejected",
                FailureKind::Authentication,
                "provider rejected the API key",
            );
        }
        if status == 403 {
            return branch(
                "providerRejected",
                FailureKind::Authorization,
                "provider denied the request",
            );
        }
        if status != 200 {
            return branch(
                "providerRejected",
                FailureKind::ProviderRejection,
                &format!("provider rejected HTTP {status}"),
            );
        }
        match providerhttp::read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => match decode(&body) {
                Some(output) => QueryAttempt::branch(happy, output, Receipt::default(), None),
                None => branch(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "provider returned unusable JSON",
                ),
            },
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => branch(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "provider response exceeded configured limit",
            ),
            Err(_) => retry(
                FailureKind::Availability,
                "provider response was interrupted",
                0.0,
            ),
        }
    }
}
