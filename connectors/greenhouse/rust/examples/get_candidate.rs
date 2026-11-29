// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_greenhouse::{
    CandidateProfile, Client, GetCandidateInput, GetCandidateOperation, new_get_candidate_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "greenhouse";

// dex:group group-id:candidates group-label:"CandidateProfiles"
// dex:explanation text:"Return the selected candidate ID and names."
struct ReturnCandidateProfile;

impl Step for ReturnCandidateProfile {
    type Input = QueryResult<Option<CandidateProfile>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetCandidateFlow {
    query: QueryStep<GetCandidateInput, GetCandidateOperation>,
    complete: ReturnCandidateProfile,
}

impl GetCandidateFlow {
    fn new(operation: GetCandidateOperation) -> Result<Self, ValidationError> {
        let complete = ReturnCandidateProfile;
        let config = QueryStepConfig::new(
            "GetCandidate",
            StepAnnotations::new(
                "candidates",
                "CandidateProfiles",
                "Read one candidate from Harvest.",
            ),
            operation,
            ConnectionRef::new("greenhouse", CONNECTION_NAME),
            |input: &GetCandidateInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_candidate_step(config)?,
            complete,
        })
    }
}

impl Flow for GetCandidateFlow {
    type StartInput = GetCandidateInput;

    fn flow_type(&self) -> &'static str {
        "RustGreenhouseGetCandidate"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetCandidateFlow::new(client.get_candidate())?)
}
#[test]
fn refreshes_and_retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::GreenhouseFixture::new("GetCandidate")?;
    let client = fixture.client()?;
    let result: CandidateProfile = support::read_once(
        || GetCandidateFlow::new(client.get_candidate()),
        GetCandidateInput {
            candidate_id: i64::MAX,
        },
    )?;
    let candidate = result;
    assert_eq!(candidate.id, i64::MAX);
    assert_eq!(candidate.first_name, "");
    assert_eq!(candidate.last_name, "Candidate");
    fixture.verify_renewal()?;
    Ok(())
}
