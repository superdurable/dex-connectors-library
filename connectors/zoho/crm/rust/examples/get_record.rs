// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_zoho_crm::{Client, GetRecordInput, GetRecordOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "zoho-crm-sales";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct GetRecordRequest {
    module: String,
    record_id: String,
    fields: Option<Vec<String>>,
}

// dex:group group-id:zoho-crm group-label:"Zoho CRM"
// dex:explanation text:"Read one Zoho CRM record by ID."
struct ReadRecord {
    operation: GetRecordOperation,
}

impl Step for ReadRecord {
    type Input = GetRecordRequest;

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
            &GetRecordInput {
                module: input.module,
                record_id: input.record_id,
                fields: input.fields.unwrap_or_default(),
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

struct GetRecordFlow {
    read: ReadRecord,
}

impl Flow for GetRecordFlow {
    type StartInput = GetRecordRequest;

    fn flow_type(&self) -> &'static str {
        "RustZohoCrmGetRecord"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetRecordFlow {
        read: ReadRecord {
            operation: client.get_record(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_zoho_crm::ZohoRecord;
    let fixture = support::fixture::RecordedProviderServer::start("getRecord")?;
    let client = fixture.client()?;
    let result: ZohoRecord = support::run_flow_once(
        || {
            Ok(GetRecordFlow {
                read: ReadRecord {
                    operation: client.get_record(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
