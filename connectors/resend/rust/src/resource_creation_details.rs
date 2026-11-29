// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    AutomationConnection, AutomationStep, CreateAutomationInput, CreateTemplateInput,
    TemplateVariable, provider_fields::ProviderFields,
};
use serde_json::{Value, value::RawValue};

pub(super) fn broadcast_detail(fields: &ProviderFields) -> Option<()> {
    crate::queries::decode_broadcast(fields)?;
    for key in ["html", "text", "preview_text"] {
        fields.value_or_default::<String>(key)?;
    }
    reply_addresses(fields)?;
    Some(())
}

fn reply_addresses(fields: &ProviderFields) -> Option<Vec<String>> {
    Some(
        fields
            .value_or_default::<Vec<Option<String>>>("reply_to")?
            .into_iter()
            .map(Option::unwrap_or_default)
            .collect(),
    )
}

pub(super) fn matches_template(
    fields: &ProviderFields,
    expected: &CreateTemplateInput,
) -> Option<bool> {
    let html = fields.value_or_default::<String>("html")?;
    let text = fields.value_or_default::<String>("text")?;
    let sender = fields.value_or_default::<String>("from")?;
    let subject = fields.value_or_default::<String>("subject")?;
    let reply = reply_addresses(fields)?;
    let variables = fields.records("variables", false, |row| {
        Some(TemplateVariable {
            key: row.value_or_default("key")?,
            r#type: row.value_or_default("type")?,
            fallback_value: row.raw_json("fallback_value").map(ToOwned::to_owned),
        })
    })?;
    Some(
        html == expected.html
            && text == expected.text
            && sender == expected.from
            && subject == expected.subject
            && reply == expected.reply_to
            && variables.len() == expected.variables.len()
            && variables.iter().zip(&expected.variables).all(|(a, b)| {
                a.key == b.key
                    && a.r#type == b.r#type
                    && same_json(a.fallback_value.as_deref(), b.fallback_value.as_deref())
            }),
    )
}

pub(super) fn matches_automation(
    fields: &ProviderFields,
    expected: &CreateAutomationInput,
) -> Option<bool> {
    let steps = fields.records("steps", false, |row| {
        Some(AutomationStep {
            key: row.value_or_default("key")?,
            r#type: row.value_or_default("type")?,
            config: row.raw_json("config").map(ToOwned::to_owned),
        })
    })?;
    let edges = fields.records("connections", false, |row| {
        Some(AutomationConnection {
            from: row.value_or_default("from")?,
            to: row.value_or_default("to")?,
            r#type: row.value_or_default("type")?,
        })
    })?;
    let expected_edges = expected.connections.as_ref()?;
    Some(
        steps.len() == expected.steps.len()
            && edges.len() == expected_edges.len()
            && steps.iter().zip(&expected.steps).all(|(a, b)| {
                a.key == b.key
                    && a.r#type == b.r#type
                    && a.config.is_some()
                    && same_json(a.config.as_deref(), b.config.as_deref())
            })
            && edges
                .iter()
                .zip(expected_edges)
                .all(|(a, b)| a.from == b.from && a.to == b.to && a.r#type == b.r#type),
    )
}

fn same_json(actual: Option<&RawValue>, expected: Option<&RawValue>) -> bool {
    match (actual, expected) {
        (None, None) => true,
        (Some(a), Some(b)) => {
            match (serde_json::from_str(a.get()), serde_json::from_str(b.get())) {
                (Ok(left), Ok(right)) => same_value(&left, &right),
                _ => false,
            }
        }
        _ => false,
    }
}

fn same_value(left: &Value, right: &Value) -> bool {
    match (left, right) {
        (Value::Number(a), Value::Number(b)) => a.as_f64() == b.as_f64(),
        (Value::Array(a), Value::Array(b)) => {
            a.len() == b.len() && a.iter().zip(b).all(|(x, y)| same_value(x, y))
        }
        (Value::Object(a), Value::Object(b)) => {
            a.len() == b.len()
                && a.iter()
                    .all(|(k, v)| b.get(k).is_some_and(|other| same_value(v, other)))
        }
        _ => left == right,
    }
}
