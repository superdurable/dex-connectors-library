// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_superdurable_oauth2_http::{
    Client, SendRequestInput, SendRequestOperation, SendRequestOutput, new_send_request_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "oauth2-http-api";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct SendRequestRequest {
    path: String,
}

// dex:group group-id:oauth2-http group-label:"OAuth 2.0 HTTP"
// dex:explanation text:"Complete the Flow with the bounded HTTP response."
struct CompleteSendRequest;

impl Step for CompleteSendRequest {
    type Input = MutationResult<Option<SendRequestOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:oauth2-http group-label:"OAuth 2.0 HTTP"
// dex:explanation text:"Read one OAuth-protected API resource."
struct PrepareSendRequest {
    mutation: Arc<MutationStep<SendRequestInput, SendRequestOperation>>,
}
impl Step for PrepareSendRequest {
    type Input = SendRequestRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<SendRequestInput, SendRequestOperation>,
        >(
            &self.mutation,
            SendRequestInput {
                path: input.path,
                ..SendRequestInput::default()
            },
        ))
    }
}

struct SendRequestFlow {
    start: PrepareSendRequest,
    mutation: Arc<MutationStep<SendRequestInput, SendRequestOperation>>,
    complete: CompleteSendRequest,
}

impl SendRequestFlow {
    fn new(operation: SendRequestOperation) -> Result<Self, ValidationError> {
        let complete = CompleteSendRequest;
        let config = MutationStepConfig::new(
            "SendRequest",
            StepAnnotations::new(
                "oauth2-http",
                "SendRequest",
                "Read one OAuth-protected API resource.",
            ),
            operation,
            ConnectionRef::new("oauth2-http", CONNECTION_NAME),
            |input: &SendRequestInput| input.clone(),
            BTreeMap::from([("completed".to_owned(), BranchTarget::to(&complete))]),
        );
        let mutation = Arc::new(new_send_request_step(config)?);
        Ok(Self {
            start: PrepareSendRequest {
                mutation: mutation.clone(),
            },
            mutation,
            complete,
        })
    }
}

impl Flow for SendRequestFlow {
    type StartInput = SendRequestRequest;

    fn flow_type(&self) -> &'static str {
        "RustOAuth2HttpSendRequest"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<SendRequestInput, SendRequestOperation>>(&self.mutation)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SendRequestFlow::new(client.send_request())?)
}

#[cfg(test)]
mod tests {
    use super::*;
    use dex_connectors_sdk::dex_sdk::FlowStatus;
    use support::fixture::{ApiReply, ProviderFixture};

    #[test]
    fn refreshes_retries_and_redacts_the_loopback_api_response() {
        let fixture = ProviderFixture::start(vec![
            ApiReply {
                method: "GET",
                path: "/api/profile",
                request_body: "",
                status: 503,
                response_body: "{}",
            },
            ApiReply {
                method: "GET",
                path: "/api/profile",
                request_body: "",
                status: 200,
                response_body: r#"{"name":"Ada","echo":"new-fixture-access-token"}"#,
            },
        ]);
        let result = support::run_once(
            || SendRequestFlow::new(fixture.client.send_request()),
            SendRequestRequest {
                path: "/profile".into(),
            },
        )
        .unwrap();
        assert_eq!(
            result.status(),
            FlowStatus::Completed,
            "{:?}",
            result.error_message()
        );
        let response = result
            .single_output::<Option<SendRequestOutput>>()
            .unwrap()
            .unwrap();
        assert_eq!(response.status_code, 200);
        assert_eq!(response.body, r#"{"name":"Ada","echo":"[REDACTED]"}"#);
        fixture.verify();
    }
}
