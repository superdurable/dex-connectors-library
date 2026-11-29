// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, failed, generated_definitions, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;
/// Selects a contact property.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetContactPropertyInput {
    /// ID is the property ID.
    pub id: String,
}
/// Selects a bounded property page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListContactPropertiesInput {
    /// Limit is the page size, from 1 through 100; zero uses Resend's default.
    pub limit: i64,
    /// After is the exclusive property ID cursor.
    pub after: String,
}
/// Contains a typed property definition.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ContactProperty {
    /// ID is the stable provider property ID.
    pub id: String,
    /// Key is the contact property identifier.
    pub key: String,
    /// Type is string or number.
    pub r#type: String,
    /// FallbackValue is the provider's default string or number.
    pub fallback_value: serde_json::Value,
}
fn decode_contact_property(fields: &ProviderFields) -> Option<ContactProperty> {
    Some(ContactProperty {
        id: fields.value_or_default("id")?,
        key: fields.value_or_default("key")?,
        r#type: fields.value_or_default("type")?,
        fallback_value: property_fallback(
            fields.optional("fallback_value").ok()?.unwrap_or_default(),
        )?,
    })
}
/// Contains one property page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ContactPropertyPage {
    /// Data contains property definitions.
    pub data: Vec<ContactProperty>,
    /// HasMore reports whether another page exists.
    pub has_more: bool,
}
fn decode_contact_property_page(fields: &ProviderFields) -> Option<ContactPropertyPage> {
    Some(ContactPropertyPage {
        data: fields
            .optional::<Vec<Option<ProviderFields>>>("data")
            .ok()??
            .into_iter()
            .map(|row| decode_contact_property(&row.unwrap_or_default()))
            .collect::<Option<_>>()?,
        has_more: fields.value_or_default("has_more")?,
    })
}
/// The getContactProperty query bound to a Resend connection.
pub struct GetContactPropertyOperation(pub(crate) Arc<Client>);
impl Query for GetContactPropertyOperation {
    type Input = GetContactPropertyInput;
    type Output = ContactProperty;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetContactProperty::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return failed(
                "getContactProperty",
                "defect",
                FailureKind::Validation,
                "Invalid Resend resource selection",
            );
        };
        self.0
            .read(call, &self.definition(), &path, "found", |fields| {
                let value = decode_contact_property(fields)?;
                (!value.id.is_empty() && !value.key.is_empty() && !value.r#type.is_empty())
                    .then_some(value)
            })
    }
}
/// Bind getContactProperty to a named Resend connection and branch targets.
pub fn new_get_contact_property_step<I>(
    config: QueryStepConfig<I, GetContactPropertyOperation>,
) -> Result<QueryStep<I, GetContactPropertyOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// The listContactProperties query bound to a Resend connection.
pub struct ListContactPropertiesOperation(pub(crate) Arc<Client>);
impl Query for ListContactPropertiesOperation {
    type Input = ListContactPropertiesInput;
    type Output = ContactPropertyPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListContactProperties::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return failed(
                "listContactProperties",
                "defect",
                FailureKind::Validation,
                "Invalid Resend resource selection",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &path,
            "listed",
            decode_contact_property_page,
        )
    }
}
/// Bind listContactProperties to a named Resend connection and branch targets.
pub fn new_list_contact_properties_step<I>(
    config: QueryStepConfig<I, ListContactPropertiesOperation>,
) -> Result<QueryStep<I, ListContactPropertiesOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

impl GetContactPropertyInput {
    fn route(&self) -> Option<String> {
        Some(format!(
            "/contact-properties/{}",
            crate::resource_query_parameters::segment(&self.id)?
        ))
    }
}

impl ListContactPropertiesInput {
    fn route(&self) -> Option<String> {
        Some(format!(
            "/contact-properties{}",
            crate::queries::resource_page_query(self.limit, &self.after, false)?
        ))
    }
}

fn property_fallback(value: serde_json::Value) -> Option<serde_json::Value> {
    use serde_json::Value;
    match value {
        Value::Array(items) => items
            .into_iter()
            .map(property_fallback)
            .collect::<Option<_>>()
            .map(Value::Array),
        Value::Object(fields) => fields
            .into_iter()
            .map(|(key, field)| Some((key, property_fallback(field)?)))
            .collect::<Option<_>>()
            .map(Value::Object),
        Value::Number(number) => {
            let number = number.as_f64()?;
            let number = if number == 0.0 { 0.0 } else { number };
            if number.fract() == 0.0 && number.abs() < 1e21 {
                return serde_json::from_str(&number.to_string()).ok();
            }
            serde_json::Number::from_f64(number).map(Value::Number)
        }
        other => Some(other),
    }
}
