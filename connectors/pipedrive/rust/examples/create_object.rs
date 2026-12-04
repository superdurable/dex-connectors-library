// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_pipedrive::{
    CRMObject, Client, CreateObjectInput, CreateObjectOperation, new_create_object_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "pipedrive";

// dex:group group-id:pipedrive-records group-label:"Pipedrive records"
// dex:explanation text:"Return the record data provided by the Pipedrive create."
struct ReturnRecords;

impl Step for ReturnRecords {
    type Input = MutationResult<Option<CRMObject>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateObjectFlow {
    create: MutationStep<CreateObjectInput, CreateObjectOperation>,
    complete: ReturnRecords,
}

impl CreateObjectFlow {
    fn new(operation: CreateObjectOperation) -> Result<Self, ValidationError> {
        Self::with_manual_review(operation, false)
    }

    fn with_manual_review(
        operation: CreateObjectOperation,
        needs_manual_review: bool,
    ) -> Result<Self, ValidationError> {
        let complete = ReturnRecords;
        let mut branches = BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]);
        if needs_manual_review {
            // Return the empty record to mark an unconfirmed create for manual review.
            branches.insert("uncertain".to_owned(), BranchTarget::to(&complete));
        }
        let config = MutationStepConfig::new(
            "CreateObject",
            StepAnnotations::new(
                "pipedrive-records",
                "Pipedrive records",
                "Create one Pipedrive record with the selected standard and custom fields.",
            ),
            operation,
            ConnectionRef::new("pipedrive", CONNECTION_NAME),
            |input: &CreateObjectInput| input.clone(),
            branches,
        );
        Ok(Self {
            create: new_create_object_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateObjectFlow {
    type StartInput = CreateObjectInput;

    fn flow_type(&self) -> &'static str {
        "RustPipedriveCreateObject"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.create).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateObjectFlow::new(client.create_object())?)
}

#[test]
fn retries_and_enforces_send_cap_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProvider::new("createObject-success")?;
    let client = fixture.client()?;
    let result: CRMObject = support::read_once(
        || CreateObjectFlow::new(client.create_object()),
        fixture.input(),
    )?;
    fixture.verify(result);

    let fixture = support::fixture::RecordedProvider::with_failures(
        "createObject-success",
        axum::http::StatusCode::INTERNAL_SERVER_ERROR,
        3,
    )?;
    let client = fixture.client()?;
    let result: CRMObject = support::read_once(
        || CreateObjectFlow::with_manual_review(client.create_object(), true),
        fixture.input(),
    )?;
    assert!(
        result.id.is_empty(),
        "the uncertain result must not claim a provider ID"
    );
    fixture.assert_calls(3);
    Ok(())
}
