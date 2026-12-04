// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, models::*, provider_fields::ProviderFields};
use serde_json::{Value, json};

type Request = Option<(String, Option<Value>)>;

fn valid_id(id: &str) -> bool {
    (1..=30).contains(&id.len()) && id.bytes().all(|c| c.is_ascii_digit())
}
fn valid_name(name: &str) -> bool {
    (1..=128).contains(&name.len())
        && name.as_bytes()[0].is_ascii_alphabetic()
        && name
            .bytes()
            .all(|c| c.is_ascii_alphanumeric() || matches!(c, b'_' | b':'))
}

fn report_request(
    client: &Client,
    property: &str,
    dimensions: &[String],
    metrics: &[String],
    limit: i64,
    operation: &str,
    mut body: Value,
) -> Request {
    if !valid_id(property)
        || dimensions.len() > 9
        || !(1..=10).contains(&metrics.len())
        || !dimensions.iter().chain(metrics).all(|s| valid_name(s))
        || !(0..=10000).contains(&limit)
    {
        return None;
    }
    let names = |values: &[String]| values.iter().map(|s| json!({"name":s})).collect::<Vec<_>>();
    body["dimensions"] = json!(names(dimensions));
    body["metrics"] = json!(names(metrics));
    body["limit"] = json!(report_limit(limit).to_string());
    Some((
        format!(
            "{}/v1beta/properties/{property}:{operation}",
            client.data_endpoint
        ),
        Some(body),
    ))
}
fn report_limit(limit: i64) -> i64 {
    if limit == 0 { 100 } else { limit }
}
fn exact_date(value: &str) -> Option<chrono::NaiveDate> {
    let date = chrono::NaiveDate::parse_from_str(value, "%Y-%m-%d").ok()?;
    (value.len() == 10 && date.format("%Y-%m-%d").to_string() == value).then_some(date)
}
pub(super) fn run_report_request(client: &Client, input: &RunReportInput) -> Request {
    if exact_date(&input.start_date)? > exact_date(&input.end_date)?
        || !(0..=1_000_000_000).contains(&input.offset)
    {
        return None;
    }
    report_request(
        client,
        &input.property_id,
        &input.dimensions,
        &input.metrics,
        input.limit,
        "runReport",
        json!({"dateRanges":[{"startDate":input.start_date,"endDate":input.end_date}],"offset":input.offset.to_string()}),
    )
}
pub(super) fn run_realtime_report_request(
    client: &Client,
    input: &RunRealtimeReportInput,
) -> Request {
    if !(0..=29).contains(&input.start_minutes_ago)
        || !(0..=input.start_minutes_ago).contains(&input.end_minutes_ago)
    {
        return None;
    }
    let start = if input.start_minutes_ago == 0 {
        29
    } else {
        input.start_minutes_ago
    };
    report_request(
        client,
        &input.property_id,
        &input.dimensions,
        &input.metrics,
        input.limit,
        "runRealtimeReport",
        json!({"minuteRanges":[{"startMinutesAgo":start,"endMinutesAgo":input.end_minutes_ago}]}),
    )
}
pub(super) fn get_property_request(client: &Client, input: &GetPropertyInput) -> Request {
    valid_id(&input.property_id).then(|| {
        (
            format!(
                "{}/v1beta/properties/{}",
                client.admin_endpoint, input.property_id
            ),
            None,
        )
    })
}
fn admin_page(endpoint: String, filter: Option<String>, requested: i64, token: &str) -> Request {
    if !(0..=200).contains(&requested) || token.len() > 4096 || token.contains(['\r', '\n']) {
        return None;
    }
    let mut query = form_urlencoded::Serializer::new(String::new());
    if let Some(filter) = filter {
        query.append_pair("filter", &filter);
    }
    query.append_pair("pageSize", &page_size(requested).to_string());
    if !token.is_empty() {
        query.append_pair("pageToken", token);
    }
    let query = query.finish().replace('*', "%2A").replace("%7E", "~");
    Some((format!("{endpoint}?{query}"), None))
}
fn page_size(size: i64) -> i64 {
    if size == 0 { 50 } else { size }
}
pub(super) fn list_properties_request(client: &Client, input: &ListPropertiesInput) -> Request {
    if !valid_id(&input.account_id) {
        return None;
    }
    admin_page(
        format!("{}/v1beta/properties", client.admin_endpoint),
        Some(format!("parent:accounts/{}", input.account_id)),
        input.page_size,
        &input.page_token,
    )
}
pub(super) fn list_data_streams_request(client: &Client, input: &ListDataStreamsInput) -> Request {
    if !valid_id(&input.property_id) {
        return None;
    }
    admin_page(
        format!(
            "{}/v1beta/properties/{}/dataStreams",
            client.admin_endpoint, input.property_id
        ),
        None,
        input.page_size,
        &input.page_token,
    )
}
pub(super) fn list_audiences_request(client: &Client, input: &ListAudiencesInput) -> Request {
    if !valid_id(&input.property_id) {
        return None;
    }
    admin_page(
        format!(
            "{}/v1alpha/properties/{}/audiences",
            client.admin_endpoint, input.property_id
        ),
        None,
        input.page_size,
        &input.page_token,
    )
}
fn fields(body: &[u8]) -> Option<ProviderFields> {
    Some(
        serde_json::from_slice::<Option<ProviderFields>>(body)
            .ok()?
            .unwrap_or_default(),
    )
}
fn text(fields: &ProviderFields, key: &str) -> Option<String> {
    Some(fields.optional(key).ok()?.unwrap_or_default())
}
fn entries(fields: &ProviderFields, key: &str) -> Option<Vec<Option<ProviderFields>>> {
    Some(fields.optional(key).ok()?.unwrap_or_default())
}
fn columns(row: &ProviderFields, key: &str, count: usize) -> Option<Vec<String>> {
    let values = entries(row, key)?;
    if values.len() != count {
        return None;
    }
    values
        .into_iter()
        .map(|cell| text(&cell.unwrap_or_default(), "value"))
        .collect()
}
fn report_page(body: &[u8], limit: i64, dimensions: usize, metrics: usize) -> Option<ReportPage> {
    let fields = fields(body)?;
    let row_count = fields
        .raw("rowcount")
        .unwrap_or("0")
        .trim_matches('"')
        .parse::<i64>()
        .ok()?;
    let wire = entries(&fields, "rows")?;
    if row_count < 0 || wire.len() > report_limit(limit) as usize {
        return None;
    }
    let mut rows = Vec::with_capacity(wire.len());
    for row in wire {
        let row = row.unwrap_or_default();
        rows.push(ReportRow {
            dimensions: columns(&row, "dimensionvalues", dimensions)?,
            metrics: columns(&row, "metricvalues", metrics)?,
        });
    }
    Some(ReportPage { rows, row_count })
}
pub(super) fn run_report_response(body: &[u8], input: &RunReportInput) -> Option<ReportPage> {
    report_page(
        body,
        input.limit,
        input.dimensions.len(),
        input.metrics.len(),
    )
}
pub(super) fn run_realtime_report_response(
    body: &[u8],
    input: &RunRealtimeReportInput,
) -> Option<ReportPage> {
    report_page(
        body,
        input.limit,
        input.dimensions.len(),
        input.metrics.len(),
    )
}
fn property(fields: ProviderFields) -> Option<Property> {
    let name = text(&fields, "name")?;
    let display_name = text(&fields, "displayname")?;
    if !name.starts_with("properties/") || display_name.is_empty() {
        return None;
    }
    Some(Property {
        name,
        display_name,
        time_zone: text(&fields, "timezone")?,
        currency_code: text(&fields, "currencycode")?,
    })
}
pub(super) fn get_property_response(body: &[u8], input: &GetPropertyInput) -> Option<Property> {
    let p = property(fields(body)?)?;
    (p.name == format!("properties/{}", input.property_id) && !p.time_zone.is_empty()).then_some(p)
}
fn page<T>(
    body: &[u8],
    key: &str,
    requested: i64,
    decode: impl Fn(ProviderFields) -> Option<T>,
) -> Option<(Vec<T>, String)> {
    let fields = fields(body)?;
    let token = text(&fields, "nextpagetoken")?;
    let wire = entries(&fields, key)?;
    if token.len() > 4096 || wire.len() > page_size(requested) as usize {
        return None;
    }
    Some((
        wire.into_iter()
            .map(|item| decode(item.unwrap_or_default()))
            .collect::<Option<_>>()?,
        token,
    ))
}
pub(super) fn list_properties_response(
    body: &[u8],
    input: &ListPropertiesInput,
) -> Option<PropertiesPage> {
    let (properties, next_page_token) = page(body, "properties", input.page_size, property)?;
    Some(PropertiesPage {
        properties,
        next_page_token,
    })
}
pub(super) fn list_audiences_response(
    body: &[u8],
    input: &ListAudiencesInput,
) -> Option<AudiencesPage> {
    let prefix = format!("properties/{}/audiences/", input.property_id);
    let (audiences, next_page_token) = page(body, "audiences", input.page_size, |fields| {
        let name = text(&fields, "name")?;
        let display_name = text(&fields, "displayname")?;
        if !name.starts_with(&prefix) || display_name.is_empty() {
            return None;
        }
        Some(Audience {
            name,
            display_name,
            description: text(&fields, "description")?,
        })
    })?;
    Some(AudiencesPage {
        audiences,
        next_page_token,
    })
}
pub(super) fn list_data_streams_response(
    body: &[u8],
    input: &ListDataStreamsInput,
) -> Option<DataStreamsPage> {
    let prefix = format!("properties/{}/dataStreams/", input.property_id);
    let (data_streams, next_page_token) = page(body, "datastreams", input.page_size, |fields| {
        let name = text(&fields, "name")?;
        let display_name = text(&fields, "displayname")?;
        let kind = text(&fields, "type")?;
        if !name.starts_with(&prefix) || display_name.is_empty() || kind.is_empty() {
            return None;
        }
        Some(DataStream {
            name,
            display_name,
            r#type: kind,
        })
    })?;
    Some(DataStreamsPage {
        data_streams,
        next_page_token,
    })
}
