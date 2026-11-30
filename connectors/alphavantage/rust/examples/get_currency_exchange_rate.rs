// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_alphavantage::{
    Client, CurrencyExchangeRateOutput, CurrencyPairInput, GetCurrencyExchangeRateOperation,
    new_get_currency_exchange_rate_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "alphavantage";

/// Start input for the application bound to the connection.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetCurrencyExchangeRateRequest {
    from_currency: String,
    to_currency: String,
}

// dex:group group-id:alphavantage group-label:"AlphaVantage"
// dex:explanation text:"Complete the Flow with the selected AlphaVantage result."
struct CompleteGetCurrencyExchangeRate;

impl Step for CompleteGetCurrencyExchangeRate {
    type Input = QueryResult<Option<CurrencyExchangeRateOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:alphavantage group-label:"AlphaVantage"
// dex:explanation text:"Read the exchange rate for a currency pair."
struct PrepareGetCurrencyExchangeRate {
    query: Arc<QueryStep<CurrencyPairInput, GetCurrencyExchangeRateOperation>>,
}
impl Step for PrepareGetCurrencyExchangeRate {
    type Input = GetCurrencyExchangeRateRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let input = CurrencyPairInput {
            from_currency: request.from_currency,
            to_currency: request.to_currency,
        };
        Ok(StepDecision::go_to::<
            QueryStep<CurrencyPairInput, GetCurrencyExchangeRateOperation>,
        >(&self.query, input))
    }
}

struct GetCurrencyExchangeRateFlow {
    start: PrepareGetCurrencyExchangeRate,
    query: Arc<QueryStep<CurrencyPairInput, GetCurrencyExchangeRateOperation>>,
    complete: CompleteGetCurrencyExchangeRate,
}

impl GetCurrencyExchangeRateFlow {
    fn new(operation: GetCurrencyExchangeRateOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetCurrencyExchangeRate;
        let config = QueryStepConfig::new(
            "GetCurrencyExchangeRate",
            StepAnnotations::new(
                "alphavantage",
                "GetCurrencyExchangeRate",
                "Read the exchange rate for a currency pair.",
            ),
            operation,
            ConnectionRef::new("alphavantage", CONNECTION_NAME),
            |input: &CurrencyPairInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_currency_exchange_rate_step(config)?);
        Ok(Self {
            start: PrepareGetCurrencyExchangeRate {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetCurrencyExchangeRateFlow {
    type StartInput = GetCurrencyExchangeRateRequest;

    fn flow_type(&self) -> &'static str {
        "RustAlphaVantageGetCurrencyExchangeRate"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<CurrencyPairInput, GetCurrencyExchangeRateOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetCurrencyExchangeRateFlow::new(
        client.get_currency_exchange_rate(),
    )?)
}

#[test]
fn retries_and_returns_get_currency_exchange_rate() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("getCurrencyExchangeRate-found")?;
    let client = provider.client()?;
    let result: CurrencyExchangeRateOutput = support::read_once(
        || GetCurrencyExchangeRateFlow::new(client.get_currency_exchange_rate()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
