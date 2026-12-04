// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_tushare::{
    Client, GetTradingDayInput, GetTradingDayOperation, GetTradingDayOutput,
    new_get_trading_day_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "tushare";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct TradingDayRequest {
    exchange: String,
    date: String,
}

// dex:group group-id:get-trading-day group-label:"GetTradingDay"
// dex:explanation text:"Complete the Flow with the selected Tushare result."
struct CompleteGetTradingDay;

impl Step for CompleteGetTradingDay {
    type Input = QueryResult<Option<GetTradingDayOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:tushare group-label:"Tushare"
// dex:explanation text:"Map the caller's selection to the Tushare query."
struct PrepareGetTradingDay {
    query: Arc<QueryStep<GetTradingDayInput, GetTradingDayOperation>>,
}
impl Step for PrepareGetTradingDay {
    type Input = TradingDayRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let lookup = GetTradingDayInput {
            exchange: request.exchange,
            date: request.date,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetTradingDayInput, GetTradingDayOperation>,
        >(&self.query, lookup))
    }
}

struct GetTradingDayFlow {
    start: PrepareGetTradingDay,
    query: Arc<QueryStep<GetTradingDayInput, GetTradingDayOperation>>,
    complete: CompleteGetTradingDay,
}

impl GetTradingDayFlow {
    fn new(operation: GetTradingDayOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetTradingDay;
        let config = QueryStepConfig::new(
            "GetTradingDay",
            StepAnnotations::new(
                "get-trading-day",
                "GetTradingDay",
                "Look up one Chinese exchange trading date.",
            ),
            operation,
            ConnectionRef::new("tushare", CONNECTION_NAME),
            |input: &GetTradingDayInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_trading_day_step(config)?);
        Ok(Self {
            start: PrepareGetTradingDay {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetTradingDayFlow {
    type StartInput = TradingDayRequest;

    fn flow_type(&self) -> &'static str {
        "RustTushareGetTradingDay"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetTradingDayInput, GetTradingDayOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetTradingDayFlow::new(client.get_trading_day())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getTradingDay")?;
    let client = fixture.client()?;
    let result: GetTradingDayOutput = support::read_once(
        || GetTradingDayFlow::new(client.get_trading_day()),
        TradingDayRequest {
            exchange: "SSE".into(),
            date: "20261113".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
