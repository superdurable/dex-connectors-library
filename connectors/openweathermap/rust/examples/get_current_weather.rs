// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_openweathermap::{
    Client, CurrentWeatherOutput, GetCurrentWeatherOperation, WeatherInput,
    new_get_current_weather_step,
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

/// Start form for the OpenWeatherMap getCurrentWeather Flow.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct GetCurrentWeatherRequest {
    latitude: f64,
    longitude: f64,
    #[serde(default)]
    units: String,
}

// dex:group group-id:get-current-weather group-label:"GetCurrentWeather"
// dex:explanation text:"Complete the Flow with the selected OpenWeatherMap result."
struct CompleteGetCurrentWeather;

impl Step for CompleteGetCurrentWeather {
    type Input = QueryResult<Option<CurrentWeatherOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:openweathermap group-label:"OpenWeatherMap"
// dex:explanation text:"Map the caller's selection to the OpenWeatherMap query."
struct PrepareGetCurrentWeather {
    query: Arc<QueryStep<WeatherInput, GetCurrentWeatherOperation>>,
}
impl Step for PrepareGetCurrentWeather {
    type Input = GetCurrentWeatherRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<WeatherInput, GetCurrentWeatherOperation>,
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

struct GetCurrentWeatherFlow {
    start: PrepareGetCurrentWeather,
    query: Arc<QueryStep<WeatherInput, GetCurrentWeatherOperation>>,
    complete: CompleteGetCurrentWeather,
}

impl GetCurrentWeatherFlow {
    fn new(operation: GetCurrentWeatherOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetCurrentWeather;
        let config = QueryStepConfig::new(
            "GetCurrentWeather",
            StepAnnotations::new(
                "get-current-weather",
                "GetCurrentWeather",
                "Read current weather for the selected coordinates.",
            ),
            operation,
            ConnectionRef::new("openweathermap", CONNECTION_NAME),
            |input: &WeatherInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_current_weather_step(config)?);
        Ok(Self {
            start: PrepareGetCurrentWeather {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetCurrentWeatherFlow {
    type StartInput = GetCurrentWeatherRequest;

    fn flow_type(&self) -> &'static str {
        "RustOpenWeatherMapGetCurrentWeather"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<WeatherInput, GetCurrentWeatherOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetCurrentWeatherFlow::new(client.get_current_weather())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getCurrentWeather")?;
    let client = fixture.client()?;
    let result: CurrentWeatherOutput = support::read_once(
        || GetCurrentWeatherFlow::new(client.get_current_weather()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
