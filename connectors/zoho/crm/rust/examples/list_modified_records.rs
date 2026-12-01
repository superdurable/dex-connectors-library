// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_zoho_crm::{Client, ListModifiedRecordsInput, ListModifiedRecordsOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "zoho-crm-sales";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct ListModifiedRecordsRequest {
    module: String,
    fields: Vec<String>,
    modified_since: Option<String>,
    cursor: Option<String>,
    limit: Option<i32>,
}

// dex:group group-id:zoho-crm group-label:"Zoho CRM"
// dex:explanation text:"Read changes after a Zoho CRM watermark."
struct ReadModifiedRecords {
    operation: ListModifiedRecordsOperation,
}

impl Step for ReadModifiedRecords {
    type Input = ListModifiedRecordsRequest;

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
            &ListModifiedRecordsInput {
                module: input.module,
                fields: input.fields,
                modified_since: input.modified_since.unwrap_or_default(),
                cursor: input.cursor.unwrap_or_default(),
                limit: input.limit.unwrap_or_default(),
            },
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "listed" {
            return Ok(StepDecision::force_fail(format!(
                "Zoho CRM read selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListModifiedRecordsFlow {
    read: ReadModifiedRecords,
}

impl Flow for ListModifiedRecordsFlow {
    type StartInput = ListModifiedRecordsRequest;

    fn flow_type(&self) -> &'static str {
        "RustZohoCrmListModifiedRecords"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListModifiedRecordsFlow {
        read: ReadModifiedRecords {
            operation: client.list_modified_records(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_zoho_crm::ListModifiedRecordsOutput;
    let fixture = support::fixture::RecordedProviderServer::start("listModifiedRecords")?;
    let client = fixture.client()?;
    let result: ListModifiedRecordsOutput = support::run_flow_once(
        || {
            Ok(ListModifiedRecordsFlow {
                read: ReadModifiedRecords {
                    operation: client.list_modified_records(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
