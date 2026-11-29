// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, EmailMetrics, GetEmailMetricsInput, GetEmailMetricsOperation,
    new_get_email_metrics_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "resend";

// dex:group group-id:get-email-metrics group-label:"Get email metrics"
// dex:explanation text:"Return the EmailMetrics result."
struct ReturnEmailMetrics;

impl Step for ReturnEmailMetrics {
    type Input = QueryResult<Option<EmailMetrics>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetEmailMetricsFlow {
    query: QueryStep<GetEmailMetricsInput, GetEmailMetricsOperation>,
    complete: ReturnEmailMetrics,
}

impl GetEmailMetricsFlow {
    fn new(operation: GetEmailMetricsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEmailMetrics;
        let config = QueryStepConfig::new(
            "GetEmailMetrics",
            StepAnnotations::new(
                "get-email-metrics",
                "Get email metrics",
                "Get email metrics from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetEmailMetricsInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_email_metrics_step(config)?,
            complete,
        })
    }
}

impl Flow for GetEmailMetricsFlow {
    type StartInput = GetEmailMetricsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetEmailMetrics"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetEmailMetricsFlow::new(client.get_email_metrics())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, EmailMetrics>("getEmailMetrics", |client| {
        GetEmailMetricsFlow::new(client.get_email_metrics())
    })
}
