// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::records::parse_id;
use dex_connectors_sdk::{Rfc3339NanoTimestamp, ValidationError};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};

/// A Notion query filter. Choose one of property, timestamp, and, or or.
/// Property filters set a Notion property type and the value required by the condition.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default)]
pub struct QueryFilter {
    /// Name or ID of the property to compare.
    pub property: String,
    /// Notion property type, such as `title`, `number`, or `date`.
    #[serde(rename = "type")]
    pub property_type: String,
    /// Compare `created_time` or `last_edited_time` instead of a property.
    pub timestamp: String,
    /// Notion comparison name, such as `equals`, `contains`, or `is_empty`.
    pub condition: String,
    /// Text or option name.
    pub text: String,
    /// Numeric value, including zero.
    pub number: Option<f64>,
    /// Checkbox value, including false.
    pub checkbox: Option<bool>,
    /// Date in YYYY-MM-DD or RFC 3339 format.
    pub date: String,
    /// Notion user ID or related page ID.
    pub id: String,
    /// Match every child filter.
    pub and: Option<Vec<QueryFilter>>,
    /// Match any child filter.
    pub or: Option<Vec<QueryFilter>>,
}

impl QueryFilter {
    /// Match every filter in a nonempty list.
    pub fn all_of(filters: Vec<Self>) -> Self {
        Self {
            and: Some(filters),
            ..Self::default()
        }
    }

    /// Match any filter in a nonempty list.
    pub fn any_of(filters: Vec<Self>) -> Self {
        Self {
            or: Some(filters),
            ..Self::default()
        }
    }
}

/// Order query rows by a property or a page timestamp.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default)]
pub struct QuerySort {
    /// Name or ID of the property to sort by.
    pub property: String,
    /// Sort by `created_time` or `last_edited_time` instead of a property.
    pub timestamp: String,
    /// `ascending` or `descending`. Blank uses ascending.
    pub direction: String,
}

pub(crate) fn encode_filter(filter: &QueryFilter) -> Result<Value, ValidationError> {
    encode_node(filter, 0, &mut 0)
}

fn encode_node(
    filter: &QueryFilter,
    depth: usize,
    conditions: &mut usize,
) -> Result<Value, ValidationError> {
    let value_count = [
        !filter.text.is_empty(),
        filter.number.is_some(),
        filter.checkbox.is_some(),
        !filter.date.is_empty(),
        !filter.id.is_empty(),
    ]
    .into_iter()
    .filter(|is_set| *is_set)
    .count();

    let (selector, name, kind) = match (
        &filter.and,
        &filter.or,
        filter.property.as_str(),
        filter.timestamp.as_str(),
    ) {
        (Some(children), None, "", "") | (None, Some(children), "", "") => {
            if depth >= 2 || !(1..=100).contains(&children.len()) {
                return Err(ValidationError::new(
                    "and/or filters support two levels with 1 to 100 children per filter",
                ));
            }
            if !filter.property_type.is_empty() || !filter.condition.is_empty() || value_count > 0 {
                return Err(ValidationError::new(
                    "an and/or filter sets no type, condition, or value",
                ));
            }
            let key = if filter.and.is_some() { "and" } else { "or" };
            let children = children
                .iter()
                .map(|child| encode_node(child, depth + 1, conditions))
                .collect::<Result<Vec<_>, _>>()?;
            return Ok(json!({key: children}));
        }
        (None, None, "", timestamp) if valid_timestamp(timestamp) => {
            if !filter.property_type.is_empty() {
                return Err(ValidationError::new(
                    "a timestamp filter sets no property type",
                ));
            }
            ("timestamp", timestamp, "timestamp")
        }
        (None, None, property, "") if valid_property(property) => {
            ("property", property, filter.property_type.as_str())
        }
        _ => {
            return Err(ValidationError::new(
                "set one valid filter selector: property, timestamp, and, or or",
            ));
        }
    };
    *conditions += 1;
    if *conditions > 100 {
        return Err(ValidationError::new(
            "a filter holds at most 100 conditions",
        ));
    }
    let value =
        encode_condition(filter, kind, selector == "timestamp", value_count).ok_or_else(|| {
            ValidationError::new("the Notion filter condition or value is invalid for its type")
        })?;
    let key = if selector == "timestamp" { name } else { kind };
    Ok(json!({selector: name, key: {filter.condition.as_str(): value}}))
}

fn encode_condition(
    filter: &QueryFilter,
    kind: &str,
    is_timestamp: bool,
    value_count: usize,
) -> Option<Value> {
    let condition = filter.condition.as_str();
    let equality = matches!(condition, "equals" | "does_not_equal");
    let membership = matches!(condition, "contains" | "does_not_contain");
    let date = is_timestamp || matches!(kind, "date" | "created_time" | "last_edited_time");
    if value_count == 0 {
        return match condition {
            "past_week" | "past_month" | "past_year" | "next_week" | "next_month" | "next_year"
            | "this_week"
                if date =>
            {
                Some(json!({}))
            }
            "is_empty" | "is_not_empty"
                if matches!(
                    kind,
                    "title"
                        | "rich_text"
                        | "url"
                        | "email"
                        | "phone_number"
                        | "number"
                        | "select"
                        | "status"
                        | "multi_select"
                        | "people"
                        | "relation"
                        | "created_by"
                        | "last_edited_by"
                        | "date"
                        | "created_time"
                        | "last_edited_time"
                        | "files"
                ) =>
            {
                Some(json!(true))
            }
            _ => None,
        };
    }
    if value_count != 1 {
        return None;
    }
    match kind {
        "title" | "rich_text" | "url" | "email" | "phone_number"
            if equality || membership || matches!(condition, "starts_with" | "ends_with") =>
        {
            filter_text(&filter.text)
        }
        "select" | "status" if equality => filter_text(&filter.text),
        "multi_select" if membership => filter_text(&filter.text),
        "people" | "relation" | "created_by" | "last_edited_by" if membership => {
            parse_id(&filter.id).map(Value::String)
        }
        "checkbox" if equality => filter.checkbox.map(Value::Bool),
        "number" | "unique_id"
            if equality
                || matches!(
                    condition,
                    "greater_than"
                        | "less_than"
                        | "greater_than_or_equal_to"
                        | "less_than_or_equal_to"
                ) =>
        {
            filter
                .number
                .filter(|number| number.is_finite())
                .map(|number| json!(number))
        }
        _ if date
            && matches!(
                condition,
                "equals" | "before" | "after" | "on_or_before" | "on_or_after"
            ) =>
        {
            validate_date(&filter.date).map(|text| json!(text))
        }
        _ => None,
    }
}

pub(crate) fn validate_date(value: &str) -> Option<&str> {
    let text = value.trim();
    let is_date =
        text.len() == 10 && Rfc3339NanoTimestamp::from_wire(&format!("{text}T00:00:00Z")).is_ok();
    (is_date || Rfc3339NanoTimestamp::from_wire(text).is_ok()).then_some(text)
}

fn filter_text(text: &str) -> Option<Value> {
    (!text.trim().is_empty() && text.chars().count() <= 2000).then(|| json!(text))
}

pub(crate) fn valid_property(name: &str) -> bool {
    !name.is_empty() && name.trim() == name && name.chars().count() <= 256
}

fn valid_timestamp(value: &str) -> bool {
    matches!(value, "created_time" | "last_edited_time")
}

pub(crate) fn encode_sorts(sorts: &[QuerySort]) -> Result<Vec<Value>, ValidationError> {
    if sorts.len() > 10 {
        return Err(ValidationError::new("a query holds at most 10 sorts"));
    }
    sorts
        .iter()
        .map(|sort| {
            let direction = match sort.direction.as_str() {
                "" | "ascending" => "ascending",
                "descending" => "descending",
                _ => {
                    return Err(ValidationError::new(
                        "sort direction is ascending or descending",
                    ));
                }
            };
            match (sort.property.as_str(), sort.timestamp.as_str()) {
                (property, "") if valid_property(property) => {
                    Ok(json!({"property": property, "direction": direction}))
                }
                ("", timestamp) if valid_timestamp(timestamp) => {
                    Ok(json!({"timestamp": timestamp, "direction": direction}))
                }
                _ => Err(ValidationError::new(
                    "set one valid sort property or timestamp",
                )),
            }
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    fn property_filter(property_type: &str, condition: &str) -> QueryFilter {
        QueryFilter {
            property: "Field".into(),
            property_type: property_type.into(),
            condition: condition.into(),
            ..Default::default()
        }
    }

    #[test]
    fn encodes_compound_filters_with_every_value_shape() {
        let filter = QueryFilter::all_of(vec![
            QueryFilter {
                number: Some(0.0),
                ..property_filter("number", "greater_than_or_equal_to")
            },
            QueryFilter {
                checkbox: Some(false),
                ..property_filter("checkbox", "equals")
            },
            QueryFilter::any_of(vec![
                QueryFilter {
                    date: " 2028-02-29 ".into(),
                    ..property_filter("date", "before")
                },
                QueryFilter {
                    timestamp: "created_time".into(),
                    condition: "past_week".into(),
                    ..Default::default()
                },
                property_filter("files", "is_not_empty"),
                QueryFilter {
                    id: "1F3C9A2E5B7D4E8A9C0123456789ABCD".into(),
                    ..property_filter("relation", "contains")
                },
                QueryFilter {
                    text: " Ready ".into(),
                    ..property_filter("status", "equals")
                },
            ]),
        ]);
        assert_eq!(
            encode_filter(&filter).unwrap(),
            json!({"and": [
                {"property": "Field", "number": {"greater_than_or_equal_to": 0.0}},
                {"property": "Field", "checkbox": {"equals": false}},
                {"or": [
                    {"property": "Field", "date": {"before": "2028-02-29"}},
                    {"timestamp": "created_time", "created_time": {"past_week": {}}},
                    {"property": "Field", "files": {"is_not_empty": true}},
                    {"property": "Field", "relation": {"contains": "1f3c9a2e-5b7d-4e8a-9c01-23456789abcd"}},
                    {"property": "Field", "status": {"equals": " Ready "}}
                ]}
            ]})
        );
    }

    #[test]
    fn rejects_invalid_conditions_values_and_compound_limits() {
        let leaf = property_filter("title", "is_empty");
        let invalid = [
            property_filter("checkbox", "is_empty"),
            property_filter("unique_id", "is_empty"),
            property_filter("files", "equals"),
            property_filter("timestamp", "past_month"),
            QueryFilter {
                number: Some(f64::INFINITY),
                ..property_filter("number", "equals")
            },
            QueryFilter {
                date: "2027-02-29".into(),
                ..property_filter("date", "before")
            },
            QueryFilter {
                text: "Ada".into(),
                number: Some(0.0),
                ..property_filter("title", "contains")
            },
            QueryFilter::all_of(vec![]),
            QueryFilter::all_of(vec![QueryFilter::any_of(vec![QueryFilter::all_of(vec![
                leaf.clone(),
            ])])]),
            QueryFilter::any_of(vec![QueryFilter::all_of(vec![leaf.clone(); 100]), leaf]),
        ];
        for filter in invalid {
            assert!(encode_filter(&filter).is_err(), "{filter:?}");
        }
    }

    #[test]
    fn encodes_sorts_in_order_and_checks_selectors() {
        let by_name = QuerySort {
            property: "Name".into(),
            ..Default::default()
        };
        let by_time = QuerySort {
            timestamp: "last_edited_time".into(),
            direction: "descending".into(),
            ..Default::default()
        };
        assert_eq!(
            encode_sorts(&[by_name.clone(), by_time.clone()]).unwrap(),
            [
                json!({"property": "Name", "direction": "ascending"}),
                json!({"timestamp": "last_edited_time", "direction": "descending"}),
            ]
        );
        assert!(
            encode_sorts(&[QuerySort {
                property: by_name.property.clone(),
                ..by_time
            }])
            .is_err()
        );
        assert!(
            encode_sorts(&vec![
                QuerySort {
                    property: "Name".into(),
                    ..Default::default()
                };
                11
            ])
            .is_err()
        );
    }
}
