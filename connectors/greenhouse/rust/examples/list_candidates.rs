// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_greenhouse::{
    CandidateProfilesPage, Client, ListCandidatesInput, ListCandidatesOperation,
    new_list_candidates_step,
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
struct ReturnCandidateProfilesPage;

impl Step for ReturnCandidateProfilesPage {
    type Input = QueryResult<Option<CandidateProfilesPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListCandidatesFlow {
    query: QueryStep<ListCandidatesInput, ListCandidatesOperation>,
    complete: ReturnCandidateProfilesPage,
}

impl ListCandidatesFlow {
    fn new(operation: ListCandidatesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnCandidateProfilesPage;
        let config = QueryStepConfig::new(
            "ListCandidates",
            StepAnnotations::new(
                "candidates",
                "CandidateProfiles",
                "Read one page of candidates from Harvest.",
            ),
            operation,
            ConnectionRef::new("greenhouse", CONNECTION_NAME),
            |input: &ListCandidatesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_candidates_step(config)?,
            complete,
        })
    }
}

impl Flow for ListCandidatesFlow {
    type StartInput = ListCandidatesInput;

    fn flow_type(&self) -> &'static str {
        "RustGreenhouseListCandidates"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListCandidatesFlow::new(client.list_candidates())?)
}
#[test]
fn refreshes_and_retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::GreenhouseFixture::new("ListCandidates")?;
    let client = fixture.client()?;
    let result: CandidateProfilesPage = support::read_once(
        || ListCandidatesFlow::new(client.list_candidates()),
        ListCandidatesInput {
            cursor: "a+/=".into(),
            page_size: 0,
        },
    )?;
    assert_eq!(result.next_cursor, "next+/=");
    assert_eq!(result.candidates.len(), 1);
    let candidate = &result.candidates[0];
    assert_eq!(candidate.id, i64::MAX);
    assert_eq!(candidate.first_name, "");
    assert_eq!(candidate.last_name, "Candidate");
    fixture.verify_renewal()?;
    Ok(())
}
