// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Credentials, RequestReceivedTrigger, RequestReceivedTriggerConfiguration,
    WebhookRequestEvent,
};
use dex_connectors_sdk::{
    ConnectionRef,
    projectconfig::{
        LoadedProject,
        trigger_inbox::{
            TriggerInboxKey, decode_trigger_configuration, new_durable_trigger_target,
        },
    },
    trigger::{TriggerBindingRef, TriggerConfig, TriggerTarget, new_trigger},
    webhooktrigger::WebhookEndpointRunner,
};
use std::{
    collections::{BTreeMap, BTreeSet},
    error::Error,
    sync::Arc,
};

/// Open one shared HTTP endpoint for a project's requestReceived bindings. Each binding replays
/// its durable inbox before the endpoint acknowledges matching new events.
pub fn new_project_request_received_endpoint_runner(
    project: &LoadedProject,
    connection_name: &str,
    routes: BTreeMap<String, Arc<dyn TriggerTarget<WebhookRequestEvent>>>,
) -> Result<WebhookEndpointRunner<Credentials, WebhookRequestEvent>, Box<dyn Error>> {
    let client = Client::from_project(project, connection_name)?;
    let endpoint = Arc::new(client.request_received_endpoint(connection_name)?);
    let connection = ConnectionRef::new("webhook", connection_name);
    let mut runners = Vec::new();
    let mut names = BTreeSet::new();
    for (name, target) in routes {
        let binding_name = name.trim();
        if binding_name.is_empty() || !names.insert(binding_name.to_owned()) {
            return Err("Missing or duplicated webhook binding name".into());
        }
        let key = TriggerInboxKey::new("webhook", connection_name, "requestReceived", binding_name);
        let configuration: RequestReceivedTriggerConfiguration =
            decode_trigger_configuration(project.configuration(), &key)?;
        let source = endpoint.new_source(configuration.into_filter()?);
        let inbox = Arc::new(project.trigger_inbox(key)?);
        let definition = RequestReceivedTrigger::definition();
        let binding = TriggerBindingRef {
            connection: connection.clone(),
            trigger: definition.trigger.clone(),
            name: binding_name.into(),
        };
        runners.push(new_trigger(TriggerConfig {
            definition,
            binding,
            source,
            target: new_durable_trigger_target(inbox, target, None),
            logger: None,
        })?);
    }
    Ok(WebhookEndpointRunner::new(endpoint, runners)?)
}
