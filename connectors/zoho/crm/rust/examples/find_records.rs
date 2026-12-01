// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_zoho_crm::{
    Client, CoqlValue, FindRecordsInput, FindRecordsOperation, RecordCondition, RecordSort,
};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "zoho-crm-sales";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct FindRecordsRequest {
    email: String,
    limit: Option<i32>,
    offset: Option<i32>,
}

// dex:group group-id:zoho-crm group-label:"Zoho CRM"
// dex:explanation text:"Search contacts by an email address."
struct ReadFindRecords {
    operation: FindRecordsOperation,
}

impl Step for ReadFindRecords {
    type Input = FindRecordsRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let call = attempt
            .new_call(
                ConnectionRef::new("zoho", CONNECTION_NAME),
                self.operation.definition().operation,
            )
            .map_err(HandlerError::from_error)?;
        let result = run_query(
            &self.operation,
            &call,
            &FindRecordsInput {
                module: "Contacts".to_owned(),
                fields: vec!["Email".to_owned()],
                conditions: vec![RecordCondition {
                    field: "Email".to_owned(),
                    operator: "=".to_owned(),
                    value: Some(CoqlValue {
                        kind: "text".to_owned(),
                        text: input.email,
                        ..CoqlValue::default()
                    }),
                }],
                sort: Some(RecordSort {
                    field: "Email".to_owned(),
                    is_descending: true,
                }),
                limit: input.limit.unwrap_or_default(),
                offset: input.offset.unwrap_or_default(),
            },
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "found" {
            return Ok(StepDecision::force_fail(format!(
                "Zoho CRM read selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct FindRecordsFlow {
    read: ReadFindRecords,
}

impl Flow for FindRecordsFlow {
    type StartInput = FindRecordsRequest;

    fn flow_type(&self) -> &'static str {
        "RustZohoCrmFindRecords"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(FindRecordsFlow {
        read: ReadFindRecords {
            operation: client.find_records(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_zoho_crm::FindRecordsOutput;
    let fixture = support::fixture::RecordedProviderServer::start("findRecords")?;
    let client = fixture.client()?;
    let result: FindRecordsOutput = support::run_flow_once(
        || {
            Ok(FindRecordsFlow {
                read: ReadFindRecords {
                    operation: client.find_records(),
                },
            })
        },
        {
            let recorded = &fixture.input;
            FindRecordsRequest {
                email: recorded["conditions"][0]["value"]["text"]
                    .as_str()
                    .unwrap()
                    .to_owned(),
                limit: Some(serde_json::from_value(recorded["limit"].clone())?),
                offset: Some(serde_json::from_value(recorded["offset"].clone())?),
            }
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
