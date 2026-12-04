// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_meta_ads_insights::{Client, ListAdsOperation, ListMarketingObjectsInput};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "meta-ads-insights";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct ListAdsRequest {
    account_id: String,
    limit: Option<i64>,
    after: Option<String>,
}

// dex:group group-id:meta-ads-insights group-label:"Meta Ads Insights"
// dex:explanation text:"Read one page of ads in an account."
struct ListAds {
    operation: ListAdsOperation,
}

impl Step for ListAds {
    type Input = ListAdsRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let call = attempt
            .new_call(
                ConnectionRef::new("meta-ads-insights", CONNECTION_NAME),
                self.operation.definition().operation,
            )
            .map_err(HandlerError::from_error)?;
        let result = run_query(
            &self.operation,
            &call,
            &ListMarketingObjectsInput {
                account_id: input.account_id,
                limit: input.limit.unwrap_or_default(),
                after: input.after.unwrap_or_default(),
            },
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "listed" {
            return Ok(StepDecision::force_fail(format!(
                "Meta Ads Insights read selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListAdsFlow {
    read: ListAds,
}

impl Flow for ListAdsFlow {
    type StartInput = ListAdsRequest;

    fn flow_type(&self) -> &'static str {
        "RustMetaAdsInsightsListAds"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListAdsFlow {
        read: ListAds {
            operation: client.list_ads(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_meta_ads_insights::MarketingObjectsPage;
    let fixture = support::fixture::RecordedProviderServer::start("listAds")?;
    let client = fixture.client()?;
    let result: MarketingObjectsPage = support::read_once(
        || {
            Ok(ListAdsFlow {
                read: ListAds {
                    operation: client.list_ads(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
