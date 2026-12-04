// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{StructuredOutput, TextGenerationRequest};
use crate::ValidationError;
use serde_json::{Map, Value};
use std::{cmp::Ordering, collections::HashSet};

impl TextGenerationRequest {
    /// Check the provider-independent input, including any requested structured output schema.
    pub fn validate_portable_request(&self) -> Result<(), ValidationError> {
        self.validate_conversation()?;
        if let Some(output) = &self.structured_output {
            output.validate()?;
        }
        Ok(())
    }
}

impl StructuredOutput {
    /// Validate the provider identifier and portable JSON Schema before dispatch.
    pub fn validate(&self) -> Result<(), ValidationError> {
        if !(1..=64).contains(&self.name.len())
            || !self
                .name
                .bytes()
                .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'_' | b'-'))
        {
            return Err(ValidationError::new("invalid structured output name"));
        }
        let schema = self
            .schema
            .as_ref()
            .ok_or_else(|| invalid("", "missing schema"))?;
        if schema.get("type").and_then(Value::as_str) != Some("object") {
            return Err(invalid("", "root must have object type"));
        }
        validate_node(schema, "", 1)
    }
}

fn invalid(pointer: &str, reason: &str) -> ValidationError {
    let location = if pointer.is_empty() {
        "the root"
    } else {
        pointer
    };
    ValidationError::new(format!("structured output schema at {location}: {reason}"))
}

fn primary_type<'a>(value: Option<&'a Value>, pointer: &str) -> Result<&'a str, ValidationError> {
    let kind = match value {
        Some(Value::String(kind)) => Some(kind.as_str()),
        Some(Value::Array(pair)) if pair.len() == 2 => match (pair[0].as_str(), pair[1].as_str()) {
            (Some("null"), Some("null")) => None,
            (Some("null"), kind) | (kind, Some("null")) => kind,
            _ => None,
        },
        _ => None,
    };
    kind.filter(|t| {
        matches!(
            *t,
            "object" | "array" | "string" | "number" | "integer" | "boolean" | "null"
        )
    })
    .ok_or_else(|| invalid(pointer, "expected a JSON type or nullable pair"))
}

fn validate_node(
    node: &Map<String, Value>,
    pointer: &str,
    depth: u8,
) -> Result<(), ValidationError> {
    if depth > 10 {
        return Err(invalid(pointer, "maximum depth is 10"));
    }
    let kind = primary_type(node.get("type"), pointer)?;
    for (name, value) in node {
        let allowed = match name.as_str() {
            "type" => true,
            "title" | "description" => value.is_string(),
            "const" => valid_scalar(value),
            "enum" => value
                .as_array()
                .is_some_and(|items| !items.is_empty() && items.iter().all(valid_scalar)),
            "properties" | "required" | "additionalProperties" => kind == "object",
            "items" | "minItems" | "maxItems" => kind == "array",
            "minLength" | "maxLength" => kind == "string",
            "format" => {
                kind == "string"
                    && matches!(value.as_str(), Some("uuid" | "date" | "time" | "date-time"))
            }
            "minimum" | "maximum" => {
                matches!(kind, "number" | "integer") && decimal(value).is_some()
            }
            _ => false,
        };
        if !allowed {
            return Err(invalid(pointer, "unsupported or invalid schema keyword"));
        }
    }
    match kind {
        "object" => validate_object(node, pointer, depth),
        "array" => {
            count_bounds(node, pointer, "minItems", "maxItems")?;
            let items = node
                .get("items")
                .and_then(Value::as_object)
                .ok_or_else(|| invalid(pointer, "arrays require an items schema"))?;
            validate_node(items, &format!("{pointer}/items"), depth + 1)
        }
        "string" => count_bounds(node, pointer, "minLength", "maxLength"),
        "number" | "integer" => {
            if let (Some(minimum), Some(maximum)) = (
                node.get("minimum").and_then(decimal),
                node.get("maximum").and_then(decimal),
            ) && minimum.compare(&maximum).is_gt()
            {
                return Err(invalid(pointer, "minimum exceeds maximum"));
            }
            Ok(())
        }
        _ => Ok(()),
    }
}

fn validate_object(
    node: &Map<String, Value>,
    pointer: &str,
    depth: u8,
) -> Result<(), ValidationError> {
    let properties = node
        .get("properties")
        .and_then(Value::as_object)
        .ok_or_else(|| invalid(pointer, "objects require properties"))?;
    if node.get("additionalProperties").and_then(Value::as_bool) != Some(false) {
        return Err(invalid(pointer, "additionalProperties must be false"));
    }
    let required = node
        .get("required")
        .and_then(Value::as_array)
        .ok_or_else(|| invalid(pointer, "objects require required"))?;
    let names: HashSet<_> = required.iter().filter_map(Value::as_str).collect();
    if names.len() != required.len()
        || names.len() != properties.len()
        || !properties.keys().all(|name| names.contains(name.as_str()))
    {
        return Err(invalid(
            pointer,
            "every property must be required exactly once",
        ));
    }
    for (name, property) in properties {
        let location = format!(
            "{pointer}/properties/{}",
            name.replace('~', "~0").replace('/', "~1")
        );
        validate_node(
            property
                .as_object()
                .ok_or_else(|| invalid(&location, "expected schema object"))?,
            &location,
            depth + 1,
        )?;
    }
    Ok(())
}

fn count_bounds(
    node: &Map<String, Value>,
    pointer: &str,
    min: &str,
    max: &str,
) -> Result<(), ValidationError> {
    let read = |name, default| match node.get(name) {
        None => Ok(default),
        Some(value) => value
            .as_i64()
            .filter(|v| *v >= 0)
            .ok_or_else(|| invalid(pointer, "count must be a nonnegative integer")),
    };
    if read(min, 0)? > read(max, i64::MAX)? {
        return Err(invalid(pointer, "minimum count exceeds maximum"));
    }
    Ok(())
}

fn valid_scalar(value: &Value) -> bool {
    value.is_string() || value.is_boolean() || value.is_null() || decimal(value).is_some()
}

// Nonzero decimals compare by sign, decimal point position, and significant digits.
struct Decimal {
    sign: i8,
    position: i32,
    digits: String,
}

impl Decimal {
    fn compare(&self, other: &Self) -> Ordering {
        if self.sign != other.sign {
            return self.sign.cmp(&other.sign);
        }
        let magnitude = self
            .position
            .cmp(&other.position)
            .then_with(|| self.digits.cmp(&other.digits));
        if self.sign < 0 {
            magnitude.reverse()
        } else {
            magnitude
        }
    }
}

fn decimal(value: &Value) -> Option<Decimal> {
    let literal = value.as_number()?.to_string();
    if literal.len() > 256 {
        return None;
    }
    let (sign, text) = literal
        .strip_prefix('-')
        .map_or((1, literal.as_str()), |s| (-1, s));
    let (mantissa, exponent) = text.split_once(['e', 'E']).unwrap_or((text, "0"));
    let exponent: i32 = exponent.parse().ok()?;
    if !(-400..=400).contains(&exponent) {
        return None;
    }
    let whole = mantissa.split('.').next()?;
    let digits = mantissa.replace('.', "");
    let significant = digits.trim_start_matches('0');
    if significant.is_empty() {
        return Some(Decimal {
            sign: 0,
            position: 0,
            digits: String::new(),
        });
    }
    let leading_zeroes = digits.len() - significant.len();
    Some(Decimal {
        sign,
        position: whole.len() as i32 - leading_zeroes as i32 + exponent,
        digits: significant.trim_end_matches('0').into(),
    })
}

impl TextGenerationRequest {
    /// Return unmodified plain text, or one validated JSON object without outer whitespace
    /// and an optional JSON Markdown fence. Errors omit generated values.
    pub fn extract_structured_answer<'a>(&self, text: &'a str) -> Result<&'a str, ValidationError> {
        let Some(output) = &self.structured_output else {
            return Ok(text);
        };
        output.validate()?;
        let answer = strip_fence(text);
        let instance: Value =
            serde_json::from_str(answer).map_err(|_| invalid("", "expected one JSON value"))?;
        let schema = output
            .schema
            .as_ref()
            .ok_or_else(|| invalid("", "missing schema"))?;
        validate_instance(&instance, schema, "")?;
        Ok(answer)
    }
}

fn strip_fence(text: &str) -> &str {
    let trimmed = text.trim();
    let Some((format, body)) = trimmed
        .strip_prefix("```")
        .and_then(|s| s.strip_suffix("```"))
        .and_then(|inner| inner.split_once('\n'))
    else {
        return trimmed;
    };
    if format.trim().is_empty() || format.trim().eq_ignore_ascii_case("json") {
        body.trim()
    } else {
        trimmed
    }
}

fn equal_scalar(expected: &Value, actual: &Value) -> bool {
    if let (Some(left), Some(right)) = (decimal(expected), decimal(actual)) {
        return left.compare(&right).is_eq();
    }
    !expected.is_number() && !actual.is_number() && expected == actual
}

fn validate_instance(
    value: &Value,
    schema: &Map<String, Value>,
    pointer: &str,
) -> Result<(), ValidationError> {
    let schema_type = schema.get("type");
    let kind = primary_type(schema_type, pointer)?;
    let numeric = decimal(value);
    let matches = if value.is_null() {
        kind == "null" || schema_type.is_some_and(Value::is_array)
    } else {
        match kind {
            "object" => value.is_object(),
            "array" => value.is_array(),
            "string" => value.is_string(),
            "boolean" => value.is_boolean(),
            "number" => numeric.is_some(),
            "integer" => numeric
                .as_ref()
                .is_some_and(|n| n.sign == 0 || n.position >= n.digits.len() as i32),
            _ => false,
        }
    };
    if !matches {
        return Err(invalid(pointer, "answer does not match the expected type"));
    }
    if schema
        .get("enum")
        .and_then(Value::as_array)
        .is_some_and(|v| !v.iter().any(|member| equal_scalar(member, value)))
        || schema.get("const").is_some_and(|v| !equal_scalar(v, value))
    {
        return Err(invalid(
            pointer,
            "answer does not match the permitted values",
        ));
    }
    if let Some(object) = value.as_object() {
        let properties = schema["properties"]
            .as_object()
            .ok_or_else(|| invalid(pointer, "invalid properties"))?;
        if object.len() != properties.len() {
            return Err(invalid(pointer, "answer fields differ from the schema"));
        }
        for (key, property) in properties {
            let field = object
                .get(key)
                .ok_or_else(|| invalid(pointer, "missing required property"))?;
            let path = format!("{pointer}/{}", key.replace('~', "~0").replace('/', "~1"));
            validate_instance(
                field,
                property
                    .as_object()
                    .ok_or_else(|| invalid(&path, "invalid property schema"))?,
                &path,
            )?;
        }
    } else if let Some(array) = value.as_array() {
        check_size(array.len(), schema, "minItems", "maxItems", pointer)?;
        let items = schema["items"]
            .as_object()
            .ok_or_else(|| invalid(pointer, "invalid item schema"))?;
        for (index, item) in array.iter().enumerate() {
            validate_instance(item, items, &format!("{pointer}/{index}"))?;
        }
    } else if let Some(string) = value.as_str() {
        check_size(
            string.chars().count(),
            schema,
            "minLength",
            "maxLength",
            pointer,
        )?;
        if let Some(format) = schema.get("format").and_then(Value::as_str)
            && !matches_format(string, format)
        {
            return Err(invalid(pointer, "answer has an invalid string format"));
        }
    } else if let Some(number) = numeric
        && (schema
            .get("minimum")
            .and_then(decimal)
            .is_some_and(|min| number.compare(&min).is_lt())
            || schema
                .get("maximum")
                .and_then(decimal)
                .is_some_and(|max| number.compare(&max).is_gt()))
    {
        return Err(invalid(pointer, "answer exceeds numeric bounds"));
    }
    Ok(())
}

fn check_size(
    size: usize,
    schema: &Map<String, Value>,
    minimum: &str,
    maximum: &str,
    pointer: &str,
) -> Result<(), ValidationError> {
    let size = size as u64;
    if schema
        .get(minimum)
        .and_then(Value::as_u64)
        .is_some_and(|n| size < n)
        || schema
            .get(maximum)
            .and_then(Value::as_u64)
            .is_some_and(|n| size > n)
    {
        Err(invalid(pointer, "answer exceeds size bounds"))
    } else {
        Ok(())
    }
}

fn matches_format(value: &str, format: &str) -> bool {
    use regex::Regex;
    use std::sync::LazyLock;
    static UUID: LazyLock<Regex> = LazyLock::new(|| {
        Regex::new(r"^[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}$").expect("UUID pattern")
    });
    static TIME: LazyLock<Regex> = LazyLock::new(|| {
        Regex::new(r"^(?:[0-9]|[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](?:[.,][0-9]+)?(?:Z|[+-](?:[01][0-9]|2[0-4]):(?:[0-5][0-9]|60))$").expect("clock pattern")
    });
    match format {
        "uuid" => UUID.is_match(value),
        "date" => valid_date(value),
        "time" => TIME.is_match(value),
        "date-time" => value
            .split_once('T')
            .is_some_and(|(date, time)| valid_date(date) && TIME.is_match(time)),
        _ => false,
    }
}

fn valid_date(value: &str) -> bool {
    let bytes = value.as_bytes();
    if bytes.len() != 10
        || bytes[4] != b'-'
        || bytes[7] != b'-'
        || !bytes
            .iter()
            .enumerate()
            .all(|(i, b)| matches!(i, 4 | 7) || b.is_ascii_digit())
    {
        return false;
    }
    let year: u16 = value[..4].parse().expect("four ASCII digits");
    let days = match &value[5..7] {
        "01" | "03" | "05" | "07" | "08" | "10" | "12" => 31,
        "04" | "06" | "09" | "11" => 30,
        "02" if year.is_multiple_of(4)
            && (!year.is_multiple_of(100) || year.is_multiple_of(400)) =>
        {
            29
        }
        "02" => 28,
        _ => return false,
    };
    (1..=days).contains(&value[8..].parse::<u8>().expect("two ASCII digits"))
}
