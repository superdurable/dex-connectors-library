// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_baidu_maps::{
    Client, GeocodeAddressInput, GeocodeAddressOperation, GeocodeAddressOutput,
    new_geocode_address_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "baidu-maps";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GeocodingRequest {
    address: String,
    #[serde(default)]
    city: String,
}

// dex:group group-id:geocode-address group-label:"GeocodeAddress"
// dex:explanation text:"Complete the Flow with the selected Baidu Maps result."
struct CompleteGeocodeAddress;

impl Step for CompleteGeocodeAddress {
    type Input = QueryResult<Option<GeocodeAddressOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:baidu-maps group-label:"Baidu Maps"
// dex:explanation text:"Map the caller's selection to the Baidu Maps query."
struct PrepareGeocodeAddress {
    query: Arc<QueryStep<GeocodeAddressInput, GeocodeAddressOperation>>,
}
impl Step for PrepareGeocodeAddress {
    type Input = GeocodingRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GeocodeAddressInput {
            address: request.address,
            city: request.city,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GeocodeAddressInput, GeocodeAddressOperation>,
        >(&self.query, filters))
    }
}

struct GeocodeAddressFlow {
    start: PrepareGeocodeAddress,
    query: Arc<QueryStep<GeocodeAddressInput, GeocodeAddressOperation>>,
    complete: CompleteGeocodeAddress,
}

impl GeocodeAddressFlow {
    fn new(operation: GeocodeAddressOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGeocodeAddress;
        let config = QueryStepConfig::new(
            "GeocodeAddress",
            StepAnnotations::new(
                "geocode-address",
                "GeocodeAddress",
                "Resolve a Chinese street address using Baidu Maps.",
            ),
            operation,
            ConnectionRef::new("baidu-maps", CONNECTION_NAME),
            |input: &GeocodeAddressInput| input.clone(),
            BTreeMap::from([("geocoded".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_geocode_address_step(config)?);
        Ok(Self {
            start: PrepareGeocodeAddress {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GeocodeAddressFlow {
    type StartInput = GeocodingRequest;

    fn flow_type(&self) -> &'static str {
        "RustBaiduMapsGeocodeAddress"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GeocodeAddressInput, GeocodeAddressOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GeocodeAddressFlow::new(client.geocode_address())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("geocodeAddress")?;
    let client = fixture.client()?;
    let result: GeocodeAddressOutput = support::read_once(
        || GeocodeAddressFlow::new(client.geocode_address()),
        GeocodingRequest {
            address: "北京市海淀区上地十街10号".into(),
            city: "北京市".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
