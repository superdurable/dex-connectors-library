// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_fofa::{Client, SearchDomainAssetsInput, SearchDomainAssetsOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "fofa";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct DomainLookup {
    domain: String,
}

// dex:group group-id:fofa-domain group-label:"FOFA domain search"
// dex:explanation text:"Read the first page of assets for the selected DNS domain."
struct ReadDomainAssets {
    operation: SearchDomainAssetsOperation,
}

impl Step for ReadDomainAssets {
    type Input = DomainLookup;

    fn options(&self) -> StepOptions<Self::Input> {
        support::query_options(&self.operation)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let result = support::query(
            &self.operation,
            context,
            CONNECTION_NAME,
            SearchDomainAssetsInput {
                domain: input.domain,
            },
        )?;
        if result.branch == "found" {
            return Ok(StepDecision::graceful_complete(result.value));
        }
        Ok(StepDecision::force_fail(format!(
            "FOFA domain search selected {}",
            result.branch
        )))
    }
}

struct SearchDomainAssetsFlow {
    read: ReadDomainAssets,
}

impl Flow for SearchDomainAssetsFlow {
    type StartInput = DomainLookup;

    fn flow_type(&self) -> &'static str {
        "RustFofaDomainAssets"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchDomainAssetsFlow {
        read: ReadDomainAssets {
            operation: client.search_domain_assets(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn reads_after_a_transient_failure_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_fofa::SearchDomainAssetsOutput;

    let fixture = support::fixture::RecordedProviderServer::start("searchDomainAssets")?;
    let client = fixture.client()?;
    let output: SearchDomainAssetsOutput = support::read_once(
        || {
            Ok(SearchDomainAssetsFlow {
                read: ReadDomainAssets {
                    operation: client.search_domain_assets(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(output)?, fixture.expected);
    fixture.verify();
    Ok(())
}
