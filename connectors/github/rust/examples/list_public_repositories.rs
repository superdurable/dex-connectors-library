// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_github::{Client, ListPublicRepositoriesInput, ListPublicRepositoriesOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "github-public-repositories";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct ListPublicRepositoriesRequest {
    login: String,
    limit: Option<i64>,
}

// dex:group group-id:github group-label:"GitHub"
// dex:explanation text:"List the public repositories owned by the selected GitHub login."
struct ListPublicRepositoriesStep {
    operation: ListPublicRepositoriesOperation,
}

impl Step for ListPublicRepositoriesStep {
    type Input = ListPublicRepositoriesRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let call = attempt
            .new_call(
                ConnectionRef::new("github", CONNECTION_NAME),
                self.operation.definition().operation,
            )
            .map_err(HandlerError::from_error)?;
        let result = run_query(
            &self.operation,
            &call,
            &ListPublicRepositoriesInput {
                login: input.login,
                limit: input.limit.unwrap_or_default(),
            },
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "repositoriesLoaded" {
            return Ok(StepDecision::force_fail(format!(
                "GitHub read selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListPublicRepositoriesFlow {
    read: ListPublicRepositoriesStep,
}

impl Flow for ListPublicRepositoriesFlow {
    type StartInput = ListPublicRepositoriesRequest;

    fn flow_type(&self) -> &'static str {
        "RustGitHubListPublicRepositories"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListPublicRepositoriesFlow {
        read: ListPublicRepositoriesStep {
            operation: client.list_public_repositories(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_github::PublicRepositories;
    let fixture = support::fixture::RecordedProvider::new("listPublicRepositories-success")?;
    let client = fixture.client(CONNECTION_NAME)?;
    let result: PublicRepositories = support::run_flow_once(
        || {
            Ok(ListPublicRepositoriesFlow {
                read: ListPublicRepositoriesStep {
                    operation: client.list_public_repositories(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
