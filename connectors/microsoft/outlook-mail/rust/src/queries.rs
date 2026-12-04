// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, GetMessageInput, Message, SearchMessagesInput, SearchMessagesOutput,
    generated_definitions, requests, results,
    transport::{Outcome, PROVIDER, Response, failure},
};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, Receipt,
    ValidationError,
};
use std::sync::Arc;

const SEARCH: &str = "searchMessages";
const GET: &str = "getMessage";

impl Client {
    /// Bind the paginated mail folder search Query.
    pub fn search_messages(self: &Arc<Self>) -> SearchMessagesOperation {
        SearchMessagesOperation(self.clone())
    }

    /// Bind a read of one message and its attachment metadata.
    pub fn get_message(self: &Arc<Self>) -> GetMessageOperation {
        GetMessageOperation(self.clone())
    }
}

/// List one page of message summaries in a mail folder.
pub struct SearchMessagesOperation(Arc<Client>);

impl Query for SearchMessagesOperation {
    type Input = SearchMessagesInput;
    type Output = SearchMessagesOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchMessages::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let request = match requests::search(input) {
            Ok(request) => request,
            Err(error) => return invalid_input(SEARCH, error.message()),
        };
        let mut session = match self.0.open(call) {
            Ok(session) => session,
            Err(response) => return failed(SEARCH, response, Receipt::default()),
        };
        let response = session.get(call, &request.path_and_query, request.has_cursor, false);
        let receipt = response.receipt(call, "");
        if response.outcome != Outcome::Success {
            return failed(SEARCH, response, receipt);
        }
        match results::search(request.folder, &response.body) {
            Some(page) => QueryAttempt::branch("searched", page, receipt, None),
            None => invalid_response(SEARCH, receipt),
        }
    }
}

/// Read the immutable Graph message ID without mutating the mailbox.
pub struct GetMessageOperation(Arc<Client>);

impl Query for GetMessageOperation {
    type Input = GetMessageInput;
    type Output = Message;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetMessage::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let id = input.message_id.trim();
        if !requests::is_id(id) {
            return invalid_input(GET, "Outlook Mail messageId is invalid");
        }
        let mut session = match self.0.open(call) {
            Ok(session) => session,
            Err(response) => return failed(GET, response, Receipt::default()),
        };
        let path = requests::message_path(id);
        let read = session.get(call, &requests::message_query(&path), false, true);
        let receipt = read.receipt(call, id);
        if read.outcome != Outcome::Success {
            return failed(GET, read, receipt);
        }
        let Some(message) = results::full_message(&read.body) else {
            return invalid_response(GET, receipt);
        };
        if !message.summary.has_attachments {
            return QueryAttempt::branch("found", message, receipt, None);
        }
        let listed = session.get(call, &requests::attachment_query(&path), false, false);
        let receipt = listed.receipt(call, id);
        if listed.outcome != Outcome::Success {
            return failed(GET, listed, receipt);
        }
        match results::attach(message, &listed.body) {
            Some(message) => QueryAttempt::branch("found", message, receipt, None),
            None => invalid_response(GET, receipt),
        }
    }
}

/// Build a search Step bound to a Microsoft Outlook Mail connection.
pub fn new_search_messages_step<I>(
    config: QueryStepConfig<I, SearchMessagesOperation>,
) -> Result<QueryStep<I, SearchMessagesOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

/// Build a single-message read Step bound to a Microsoft Outlook Mail connection.
pub fn new_get_message_step<I>(
    config: QueryStepConfig<I, GetMessageOperation>,
) -> Result<QueryStep<I, GetMessageOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

fn require_provider(provider: &str) -> Result<(), ValidationError> {
    if provider == PROVIDER {
        Ok(())
    } else {
        Err(ValidationError::new(
            "Outlook Mail connection provider differs",
        ))
    }
}

fn invalid_input<O: Default>(operation: &str, message: &str) -> QueryAttempt<O> {
    QueryAttempt::branch(
        "defect",
        O::default(),
        Receipt::default(),
        Some(failure(operation, FailureKind::Validation, message)),
    )
}

fn invalid_response<O: Default>(operation: &str, receipt: Receipt) -> QueryAttempt<O> {
    QueryAttempt::branch(
        "invalidResponse",
        O::default(),
        receipt,
        Some(failure(
            operation,
            FailureKind::Protocol,
            "Microsoft Graph returned invalid mail data",
        )),
    )
}

fn failed<O: Default>(operation: &str, response: Response, receipt: Receipt) -> QueryAttempt<O> {
    let problem = failure(
        operation,
        response.failure.expect("non-successful Graph request"),
        "Microsoft Graph request could not be completed",
    );
    let branch = match response.outcome {
        Outcome::Retry | Outcome::Ambiguous => {
            return QueryAttempt::retry(problem, response.retry_after);
        }
        Outcome::Defect => "defect",
        Outcome::Invalid => "invalidResponse",
        Outcome::MissingItem if operation == GET => "notFound",
        _ => "providerRejected",
    };
    QueryAttempt::branch(branch, O::default(), receipt, Some(problem))
}
