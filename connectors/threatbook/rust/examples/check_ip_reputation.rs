// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_threatbook::{
    CheckIPReputationInput, CheckIPReputationOperation, CheckIPReputationOutput, Client,
    new_check_ip_reputation_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "threatbook";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct CheckIPReputationRequest {
    #[serde(default)]
    ip_address: String,
}

// dex:group group-id:reputation group-label:"CheckIPReputation"
// dex:explanation text:"Complete the Flow with the selected ThreatBook result."
struct CompleteCheckIPReputation;

impl Step for CompleteCheckIPReputation {
    type Input = QueryResult<Option<CheckIPReputationOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:threatbook group-label:"ThreatBook"
// dex:explanation text:"Map the caller's selection to the ThreatBook query."
struct PrepareCheckIPReputation {
    query: Arc<QueryStep<CheckIPReputationInput, CheckIPReputationOperation>>,
}
impl Step for PrepareCheckIPReputation {
    type Input = CheckIPReputationRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let filters = CheckIPReputationInput {
            ip_address: input.ip_address,
        };
        Ok(StepDecision::go_to::<
            QueryStep<CheckIPReputationInput, CheckIPReputationOperation>,
        >(&self.query, filters))
    }
}

struct CheckIPReputationFlow {
    start: PrepareCheckIPReputation,
    query: Arc<QueryStep<CheckIPReputationInput, CheckIPReputationOperation>>,
    complete: CompleteCheckIPReputation,
}

impl CheckIPReputationFlow {
    fn new(operation: CheckIPReputationOperation) -> Result<Self, ValidationError> {
        let complete = CompleteCheckIPReputation;
        let config = QueryStepConfig::new(
            "CheckIPReputation",
            StepAnnotations::new(
                "reputation",
                "CheckIPReputation",
                "Check ThreatBook IP reputation.",
            ),
            operation,
            ConnectionRef::new("threatbook", CONNECTION_NAME),
            |input: &CheckIPReputationInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_check_ip_reputation_step(config)?);
        Ok(Self {
            start: PrepareCheckIPReputation {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for CheckIPReputationFlow {
    type StartInput = CheckIPReputationRequest;

    fn flow_type(&self) -> &'static str {
        "RustThreatBookCheckIPReputation"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<CheckIPReputationInput, CheckIPReputationOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CheckIPReputationFlow::new(client.check_ip_reputation())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "checkIPReputation-success",
    ));
    let (client, connections) = fixture.client()?;
    for run in 1..=2 {
        let result: CheckIPReputationOutput = support::read_once(
            || CheckIPReputationFlow::new(client.check_ip_reputation()),
            serde_json::from_value(fixture.scenario["input"].clone())?,
        )?;
        assert_eq!(
            serde_json::to_value(result)?,
            fixture.scenario["expected"]["output"]
        );
        assert_eq!(
            fixture.calls.load(std::sync::atomic::Ordering::SeqCst),
            run + 1
        );
        if run == 1 {
            use dex_connectors_sdk::projectconfig::{ConnectionKey, CredentialMaterial};
            connections.replace_credential(
                &ConnectionKey::new("threatbook", "threatbook"),
                1,
                &CredentialMaterial {
                    credentials: serde_json::from_value(
                        serde_json::json!({"apiKey":"rotated-key"}),
                    )?,
                    expires_at: None,
                    auth_method: "api_key".into(),
                },
            )?;
        }
    }
    Ok(())
}
