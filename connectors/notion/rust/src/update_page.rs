// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Page, PropertyValue,
    client::OperationFailure,
    generated_definitions,
    properties::encode_properties,
    queries::require_notion,
    records::{PageRecord, parse_id},
};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::json;
use std::{collections::BTreeMap, sync::Arc};

const OPERATION: &str = "updatePageProperties";

/// Set absolute values on a shared Notion page.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdatePagePropertiesInput {
    /// Dashed or compact page ID, or an HTTPS Notion page link.
    pub page_id: String,
    /// One to 100 properties to replace. Omitted properties keep their current values.
    pub properties: BTreeMap<String, PropertyValue>,
}

/// Page returned after Notion applies the update.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default)]
pub struct UpdatePagePropertiesOutput {
    /// Updated page. Empty on a terminal failure branch.
    pub page: Page,
}

impl Client {
    /// Bind the page property Mutation to this client's Notion connection.
    pub fn update_page_properties(self: &Arc<Self>) -> UpdatePagePropertiesOperation {
        UpdatePagePropertiesOperation(self.clone())
    }
}

/// Replace listed page properties. Repeating the same update converges on the same values.
pub struct UpdatePagePropertiesOperation(Arc<Client>);

impl Mutation for UpdatePagePropertiesOperation {
    type Input = UpdatePagePropertiesInput;
    type Output = UpdatePagePropertiesOutput;

    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdatePageProperties::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        match self.update(call, input) {
            Ok((page, receipt)) => MutationAttempt::branch(
                "updated",
                UpdatePagePropertiesOutput { page },
                receipt,
                None,
            ),
            Err(failure) => failure.mutation(OPERATION, UpdatePagePropertiesOutput::default()),
        }
    }
}

impl UpdatePagePropertiesOperation {
    fn update(
        &self,
        call: &Call<'_>,
        input: &UpdatePagePropertiesInput,
    ) -> Result<(Page, Receipt), OperationFailure> {
        let page_id = parse_id(&input.page_id).ok_or_else(|| {
            OperationFailure::invalid().with_message("Use a Notion page ID or link")
        })?;
        if input.properties.is_empty() {
            return Err(
                OperationFailure::invalid().with_message("Set at least one Notion property")
            );
        }
        let properties = encode_properties(&input.properties)
            .map_err(|message| OperationFailure::invalid().with_message(message))?;
        let response = self
            .0
            .open_write(call)?
            .update_properties(&page_id, json!({"properties": properties}))?;
        let page = serde_json::from_slice::<PageRecord>(&response.body)
            .ok()
            .and_then(PageRecord::output)
            .filter(|page| page.id == page_id)
            .ok_or_else(|| {
                OperationFailure::retry(FailureKind::Protocol, 0.0)
                    .with_message("Notion accepted the update but returned an unusable page")
            })?;
        Ok((page, response.receipt(&page_id)))
    }
}

/// Build a Notion Step that replaces page property values.
pub fn new_update_page_properties_step<I>(
    config: MutationStepConfig<I, UpdatePagePropertiesOperation>,
) -> Result<MutationStep<I, UpdatePagePropertiesOperation>, ValidationError> {
    require_notion(&config.connection.provider)?;
    MutationStep::new(config)
}
