// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::{ValidationError, go_json::to_go_json_string};
use serde_json::Value;

pub(crate) fn describe_constraints(
    schema: &mut Value,
    moves_format: bool,
) -> Result<(), ValidationError> {
    transform_schema(schema, moves_format, false)
}

pub(crate) fn transform_schema(
    schema: &mut Value,
    moves_format: bool,
    removes_title: bool,
) -> Result<(), ValidationError> {
    let keywords: &[&str] = if moves_format {
        &[
            "format",
            "maxItems",
            "maxLength",
            "maximum",
            "minItems",
            "minLength",
            "minimum",
        ]
    } else {
        &[
            "maxItems",
            "maxLength",
            "maximum",
            "minItems",
            "minLength",
            "minimum",
        ]
    };
    transform_keywords(schema, keywords, removes_title)
}

pub(crate) fn transform_keywords(
    schema: &mut Value,
    keywords: &[&str],
    removes_title: bool,
) -> Result<(), ValidationError> {
    let Some(node) = schema.as_object_mut() else {
        return Ok(());
    };
    if removes_title {
        node.remove("title");
    }
    let mut notes = Vec::new();
    for &keyword in keywords {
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
            transform_keywords(child, keywords, removes_title)?;
        }
    }
    if let Some(items) = node.get_mut("items") {
        transform_keywords(items, keywords, removes_title)?;
    }
    Ok(())
}

pub(crate) fn append_json_instruction(
    system: &mut String,
    output: &dex_connectors_sdk::textgen::StructuredOutput,
) -> Result<(), ValidationError> {
    let encoded = to_go_json_string(&output.schema)
        .map_err(|_| ValidationError::new("invalid structured output schema"))?;
    if !system.is_empty() {
        system.push_str("\n\n");
    }
    system.push_str(&format!("Respond with only one JSON object, without Markdown code fences, that matches the JSON Schema named \"{}\"",output.name));
    if !output.description.is_empty() {
        system.push_str(&format!(" ({})", output.description));
    }
    system.push_str(":\n");
    system.push_str(&encoded);
    Ok(())
}
