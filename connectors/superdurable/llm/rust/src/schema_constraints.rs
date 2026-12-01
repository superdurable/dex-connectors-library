// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::{ValidationError, go_json::to_go_json_string};
use serde_json::Value;

pub(crate) fn describe_constraints(
    schema: &mut Value,
    moves_format: bool,
) -> Result<(), ValidationError> {
    let Some(node) = schema.as_object_mut() else {
        return Ok(());
    };
    let mut notes = Vec::new();
    for keyword in [
        "format",
        "maxItems",
        "maxLength",
        "maximum",
        "minItems",
        "minLength",
        "minimum",
    ] {
        if keyword == "format" && !moves_format {
            continue;
        }
        if let Some(value) = node.remove(keyword) {
            let encoded = to_go_json_string(&value)
                .map_err(|_| ValidationError::new("invalid structured output constraint"))?;
            notes.push(format!("{keyword}: {encoded}"));
        }
    }
    if !notes.is_empty() {
        let prior = node
            .get("description")
            .and_then(Value::as_str)
            .filter(|s| !s.is_empty())
            .map(|s| format!("{s} "))
            .unwrap_or_default();
        node.insert(
            "description".into(),
            format!("{prior}({})", notes.join(", ")).into(),
        );
    }
    if let Some(properties) = node.get_mut("properties").and_then(Value::as_object_mut) {
        for child in properties.values_mut() {
            describe_constraints(child, moves_format)?;
        }
    }
    if let Some(items) = node.get_mut("items") {
        describe_constraints(items, moves_format)?;
    }
    Ok(())
}
