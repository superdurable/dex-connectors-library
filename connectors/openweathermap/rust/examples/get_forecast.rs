// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_openweathermap::{
    Client, ForecastOutput, GetForecastOperation, WeatherInput, new_get_forecast_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "openweathermap";

/// Start form for the OpenWeatherMap getForecast Flow.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct GetForecastRequest {
    latitude: f64,
    longitude: f64,
    #[serde(default)]
    units: String,
}

// dex:group group-id:get-forecast group-label:"GetForecast"
// dex:explanation text:"Complete the Flow with the selected OpenWeatherMap result."
struct CompleteGetForecast;

impl Step for CompleteGetForecast {
    type Input = QueryResult<Option<ForecastOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:openweathermap group-label:"OpenWeatherMap"
// dex:explanation text:"Map the caller's selection to the OpenWeatherMap query."
struct PrepareGetForecast {
    query: Arc<QueryStep<WeatherInput, GetForecastOperation>>,
}
impl Step for PrepareGetForecast {
    type Input = GetForecastRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<WeatherInput, GetForecastOperation>,
        >(
            &self.query,
            WeatherInput {
                latitude: request.latitude,
                longitude: request.longitude,
                units: request.units,
            },
        ))
    }
}

struct GetForecastFlow {
    start: PrepareGetForecast,
    query: Arc<QueryStep<WeatherInput, GetForecastOperation>>,
    complete: CompleteGetForecast,
}

impl GetForecastFlow {
    fn new(operation: GetForecastOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetForecast;
        let config = QueryStepConfig::new(
            "GetForecast",
            StepAnnotations::new(
                "get-forecast",
                "GetForecast",
                "Read the five-day forecast for the selected coordinates.",
            ),
            operation,
            ConnectionRef::new("openweathermap", CONNECTION_NAME),
            |input: &WeatherInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_forecast_step(config)?);
        Ok(Self {
            start: PrepareGetForecast {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetForecastFlow {
    type StartInput = GetForecastRequest;

    fn flow_type(&self) -> &'static str {
        "RustOpenWeatherMapGetForecast"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<WeatherInput, GetForecastOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetForecastFlow::new(client.get_forecast())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getForecast")?;
    let client = fixture.client()?;
    let result: ForecastOutput = support::read_once(
        || GetForecastFlow::new(client.get_forecast()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
