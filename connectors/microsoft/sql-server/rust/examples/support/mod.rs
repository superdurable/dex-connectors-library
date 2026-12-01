// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Flow, Registry, StepOptions, Value, Worker, WorkerOptions,
};
use dex_connectors_sdk::{StepDefaults, default_connector_step_execute_retry_policy};
#[cfg(test)]
use dex_connectors_sdk::{
    ValidationError,
    dex_sdk::{Client, ClientOptions, FlowStatus},
};
use std::error::Error;
use std::sync::Arc;
#[cfg(test)]
use std::time::{Duration, SystemTime, UNIX_EPOCH};

pub fn serve<F: Flow + 'static>(flow: F) -> Result<(), Box<dyn Error>> {
    let registry = Registry::new().register(flow)?;
    let directory = tempfile::tempdir()?;
    let cache = Arc::new(BlobCache::open(BlobCacheConfig::new(
        directory.path(),
        16 << 20,
        1000,
    )?)?);
    let address =
        std::env::var("DEX_FLOW_SERVICE_ADDRESS").unwrap_or_else(|_| "127.0.0.1:8801".into());
    let worker = Worker::try_new(
        registry,
        Arc::clone(&cache),
        WorkerOptions::new().server_address(address),
    )?;
    let result = worker.start();
    cache.close()?;
    result?;
    Ok(())
}

#[cfg(test)]
pub fn read_once<F: Flow + 'static, O: dex_connectors_sdk::dex_sdk::Value>(
    new_flow: impl Fn() -> Result<F, ValidationError>,
    input: F::StartInput,
) -> Result<O, Box<dyn Error>> {
    let result = run_once(new_flow, input)?;
    if result.status() != FlowStatus::Completed {
        return Err(format!(
            "SQL Server Flow ended with {:?}: {}",
            result.status(),
            result.error_message().unwrap_or("no reported error")
        )
        .into());
    }
    Ok(result.single_output::<O>()?)
}

#[cfg(test)]
pub fn run_once<F: Flow + 'static>(
    new_flow: impl Fn() -> Result<F, ValidationError>,
    input: F::StartInput,
) -> Result<dex_connectors_sdk::dex_sdk::FlowResult, Box<dyn Error>> {
    let registry = Registry::new().register(new_flow()?)?;
    let directory = tempfile::tempdir()?;
    let cache = Arc::new(BlobCache::open(BlobCacheConfig::new(
        directory.path(),
        16 << 20,
        1000,
    )?)?);
    let address =
        std::env::var("DEX_FLOW_SERVICE_ADDRESS").unwrap_or_else(|_| "127.0.0.1:8801".into());
    let worker = Arc::new(Worker::try_new(
        registry.clone(),
        cache.clone(),
        WorkerOptions::new().server_address(&address),
    )?);
    let client = Client::try_new(
        registry,
        cache.clone(),
        ClientOptions::new().server_address(address),
    )?;
    let running_worker = worker.clone();
    let thread = std::thread::spawn(move || running_worker.start());
    let verification = (|| -> Result<_, Box<dyn Error>> {
        tokio::runtime::Builder::new_current_thread()
            .enable_all()
            .build()?
            .block_on(async {
                tokio::time::timeout(Duration::from_secs(30), worker.wait_pull_registered()).await
            })??;
        let flow = new_flow()?;
        let flow_id = format!(
            "{}-{}",
            flow.flow_type(),
            SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
        );
        client.start_flow(&flow, &flow_id, input)?;
        let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
        Ok(result)
    })();
    worker.stop();
    thread.join().expect("Worker thread")?;
    cache.close()?;
    verification
}

#[cfg(test)]
pub mod fixture;

pub(crate) fn step_options<Input: Value>(defaults: StepDefaults) -> StepOptions<Input> {
    let options = StepOptions::new()
        .execute_method_timeout(defaults.execute_method_timeout)
        .execute_durability(defaults.execute_durability.to_dex_step_durability())
        .execute_retry(
            defaults
                .execute_retry
                .unwrap_or_else(default_connector_step_execute_retry_policy)
                .to_dex_retry_policy(),
        );
    if defaults.heartbeat_timeout.is_zero() {
        options
    } else {
        options.heartbeat_timeout(defaults.heartbeat_timeout)
    }
}
