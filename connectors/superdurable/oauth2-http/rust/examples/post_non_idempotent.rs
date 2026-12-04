// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_superdurable_oauth2_http::{
    Client, PostNonIdempotentInput, PostNonIdempotentOperation, SendRequestOutput,
    new_post_non_idempotent_step,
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
struct PostNonIdempotentRequest {
    path: String,
    body: String,
}

// dex:group group-id:oauth2-http group-label:"OAuth 2.0 HTTP"
// dex:explanation text:"Complete the Flow with the bounded HTTP response."
struct CompletePostNonIdempotent;

impl Step for CompletePostNonIdempotent {
    type Input = MutationResult<Option<SendRequestOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:oauth2-http group-label:"OAuth 2.0 HTTP"
// dex:explanation text:"Send one POST with a durable single-dispatch checkpoint."
struct PreparePostNonIdempotent {
    mutation: Arc<MutationStep<PostNonIdempotentInput, PostNonIdempotentOperation>>,
}
impl Step for PreparePostNonIdempotent {
    type Input = PostNonIdempotentRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<PostNonIdempotentInput, PostNonIdempotentOperation>,
        >(
            &self.mutation,
            PostNonIdempotentInput {
                path: input.path,
                body: input.body,
                ..PostNonIdempotentInput::default()
            },
        ))
    }
}

struct PostNonIdempotentFlow {
    start: PreparePostNonIdempotent,
    mutation: Arc<MutationStep<PostNonIdempotentInput, PostNonIdempotentOperation>>,
    complete: CompletePostNonIdempotent,
}

impl PostNonIdempotentFlow {
    fn new(operation: PostNonIdempotentOperation) -> Result<Self, ValidationError> {
        let complete = CompletePostNonIdempotent;
        let config = MutationStepConfig::new(
            "PostNonIdempotent",
            StepAnnotations::new(
                "oauth2-http",
                "PostNonIdempotent",
                "Send one POST with a durable single-dispatch checkpoint.",
            ),
            operation,
            ConnectionRef::new("oauth2-http", CONNECTION_NAME),
            |input: &PostNonIdempotentInput| input.clone(),
            BTreeMap::from([("completed".to_owned(), BranchTarget::to(&complete))]),
        );
        let mutation = Arc::new(new_post_non_idempotent_step(config)?);
        Ok(Self {
            start: PreparePostNonIdempotent {
                mutation: mutation.clone(),
            },
            mutation,
            complete,
        })
    }
}

impl Flow for PostNonIdempotentFlow {
    type StartInput = PostNonIdempotentRequest;

    fn flow_type(&self) -> &'static str {
        "RustOAuth2HttpPostNonIdempotent"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<PostNonIdempotentInput, PostNonIdempotentOperation>>(&self.mutation)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(PostNonIdempotentFlow::new(client.post_non_idempotent())?)
}

#[cfg(test)]
mod tests {
    use super::*;
    use dex_connectors_sdk::dex_sdk::FlowStatus;
    use support::fixture::{ApiReply, ProviderFixture};

    #[test]
    fn retries_only_the_confirmed_deferral() {
        let fixture = ProviderFixture::start(vec![
            ApiReply {
                method: "POST",
                path: "/api/orders",
                request_body: "{}",
                status: 503,
                response_body: "{}",
            },
            ApiReply {
                method: "POST",
                path: "/api/orders",
                request_body: "{}",
                status: 201,
                response_body: r#"{"id":"order-1"}"#,
            },
        ]);
        let result = support::run_once(
            || PostNonIdempotentFlow::new(fixture.client.post_non_idempotent()),
            PostNonIdempotentRequest {
                path: "/orders".into(),
                body: "{}".into(),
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
        assert_eq!(response.status_code, 201);
        assert_eq!(response.body, r#"{"id":"order-1"}"#);
        fixture.verify();
        stops_after_one_unconfirmed_send();
    }

    fn stops_after_one_unconfirmed_send() {
        let fixture = ProviderFixture::start(vec![ApiReply {
            method: "POST",
            path: "/api/orders",
            request_body: "{}",
            status: 500,
            response_body: "{}",
        }]);
        let result = support::run_once(
            || PostNonIdempotentFlow::new(fixture.client.post_non_idempotent()),
            PostNonIdempotentRequest {
                path: "/orders".into(),
                body: "{}".into(),
            },
        )
        .unwrap();
        assert_eq!(result.status(), FlowStatus::Failed);
        assert!(format!("{:?}", result.error_message()).contains("uncertain"));
        fixture.verify();
    }
}
