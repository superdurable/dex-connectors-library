// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_zoho_crm::{Client, ListModuleFieldsInput, ListModuleFieldsOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "zoho-crm-sales";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct ListModuleFieldsRequest {
    module: String,
}

// dex:group group-id:zoho-crm group-label:"Zoho CRM"
// dex:explanation text:"Read the field metadata for a Zoho CRM module."
struct ReadModuleFields {
    operation: ListModuleFieldsOperation,
}

impl Step for ReadModuleFields {
    type Input = ListModuleFieldsRequest;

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
            &ListModuleFieldsInput {
                module: input.module,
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

struct ListModuleFieldsFlow {
    read: ReadModuleFields,
}

impl Flow for ListModuleFieldsFlow {
    type StartInput = ListModuleFieldsRequest;

    fn flow_type(&self) -> &'static str {
        "RustZohoCrmListModuleFields"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListModuleFieldsFlow {
        read: ReadModuleFields {
            operation: client.list_module_fields(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_zoho_crm::ListModuleFieldsOutput;
    let fixture = support::fixture::RecordedProviderServer::start("listModuleFields")?;
    let client = fixture.client()?;
    let result: ListModuleFieldsOutput = support::run_flow_once(
        || {
            Ok(ListModuleFieldsFlow {
                read: ReadModuleFields {
                    operation: client.list_module_fields(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
