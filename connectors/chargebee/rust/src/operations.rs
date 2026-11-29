// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::ChargebeeFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use serde::Serialize;
use serde_json::Value;
use std::{sync::Arc, time::SystemTime};

/// Read one subscription by its Chargebee ID.
pub struct GetSubscriptionOperation(pub(crate) Arc<Client>);
impl Query for GetSubscriptionOperation {
    type Input = GetSubscriptionInput;
    type Output = SubscriptionStatus;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetSubscription::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "getSubscription",
            "found",
            item_path("subscriptions", &input.subscription_id),
            |root| {
                subscription(
                    &root.optional("subscription").ok()??,
                    &input.subscription_id,
                )
            },
        )
    }
}
/// Bind the getSubscription query to its connection and branch targets.
pub fn new_get_subscription_step<I>(
    config: QueryStepConfig<I, GetSubscriptionOperation>,
) -> Result<QueryStep<I, GetSubscriptionOperation>, ValidationError> {
    if config.connection.provider != "chargebee" {
        return Err(ValidationError::new(
            "Chargebee connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// List a page of subscription metadata.
pub struct ListSubscriptionsOperation(pub(crate) Arc<Client>);
impl Query for ListSubscriptionsOperation {
    type Input = ListSubscriptionsInput;
    type Output = SubscriptionPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListSubscriptions::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "listSubscriptions",
            "listed",
            page_path("subscriptions", input.limit, &input.offset),
            |root| {
                let (items, next_offset) = page(root, "subscription", subscription)?;
                Some(SubscriptionPage {
                    subscriptions: items,
                    next_offset,
                })
            },
        )
    }
}
/// Bind the listSubscriptions query to its connection and branch targets.
pub fn new_list_subscriptions_step<I>(
    config: QueryStepConfig<I, ListSubscriptionsOperation>,
) -> Result<QueryStep<I, ListSubscriptionsOperation>, ValidationError> {
    if config.connection.provider != "chargebee" {
        return Err(ValidationError::new(
            "Chargebee connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// Read one customer by its Chargebee ID.
pub struct GetCustomerOperation(pub(crate) Arc<Client>);
impl Query for GetCustomerOperation {
    type Input = GetCustomerInput;
    type Output = CustomerIdentity;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetCustomer::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "getCustomer",
            "found",
            item_path("customers", &input.customer_id),
            |root| customer(&root.optional("customer").ok()??, &input.customer_id),
        )
    }
}
/// Bind the getCustomer query to its connection and branch targets.
pub fn new_get_customer_step<I>(
    config: QueryStepConfig<I, GetCustomerOperation>,
) -> Result<QueryStep<I, GetCustomerOperation>, ValidationError> {
    if config.connection.provider != "chargebee" {
        return Err(ValidationError::new(
            "Chargebee connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// List a page of customer metadata.
pub struct ListCustomersOperation(pub(crate) Arc<Client>);
impl Query for ListCustomersOperation {
    type Input = ListCustomersInput;
    type Output = CustomerPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListCustomers::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "listCustomers",
            "listed",
            page_path("customers", input.limit, &input.offset),
            |root| {
                let (items, next_offset) = page(root, "customer", customer)?;
                Some(CustomerPage {
                    customers: items,
                    next_offset,
                })
            },
        )
    }
}
/// Bind the listCustomers query to its connection and branch targets.
pub fn new_list_customers_step<I>(
    config: QueryStepConfig<I, ListCustomersOperation>,
) -> Result<QueryStep<I, ListCustomersOperation>, ValidationError> {
    if config.connection.provider != "chargebee" {
        return Err(ValidationError::new(
            "Chargebee connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// Read one invoice by its Chargebee ID.
pub struct GetInvoiceOperation(pub(crate) Arc<Client>);
impl Query for GetInvoiceOperation {
    type Input = GetInvoiceInput;
    type Output = InvoiceStatus;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetInvoice::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "getInvoice",
            "found",
            item_path("invoices", &input.invoice_id),
            |root| invoice(&root.optional("invoice").ok()??, &input.invoice_id),
        )
    }
}
/// Bind the getInvoice query to its connection and branch targets.
pub fn new_get_invoice_step<I>(
    config: QueryStepConfig<I, GetInvoiceOperation>,
) -> Result<QueryStep<I, GetInvoiceOperation>, ValidationError> {
    if config.connection.provider != "chargebee" {
        return Err(ValidationError::new(
            "Chargebee connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// List a page of invoice metadata.
pub struct ListInvoicesOperation(pub(crate) Arc<Client>);
impl Query for ListInvoicesOperation {
    type Input = ListInvoicesInput;
    type Output = InvoicePage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListInvoices::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "listInvoices",
            "listed",
            page_path("invoices", input.limit, &input.offset),
            |root| {
                let (items, next_offset) = page(root, "invoice", invoice)?;
                Some(InvoicePage {
                    invoices: items,
                    next_offset,
                })
            },
        )
    }
}
/// Bind the listInvoices query to its connection and branch targets.
pub fn new_list_invoices_step<I>(
    config: QueryStepConfig<I, ListInvoicesOperation>,
) -> Result<QueryStep<I, ListInvoicesOperation>, ValidationError> {
    if config.connection.provider != "chargebee" {
        return Err(ValidationError::new(
            "Chargebee connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// Read one event by its Chargebee ID.
pub struct GetEventOperation(pub(crate) Arc<Client>);
impl Query for GetEventOperation {
    type Input = GetEventInput;
    type Output = EventSummary;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetEvent::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "getEvent",
            "found",
            item_path("events", &input.event_id),
            |root| event(&root.optional("event").ok()??, &input.event_id),
        )
    }
}
/// Bind the getEvent query to its connection and branch targets.
pub fn new_get_event_step<I>(
    config: QueryStepConfig<I, GetEventOperation>,
) -> Result<QueryStep<I, GetEventOperation>, ValidationError> {
    if config.connection.provider != "chargebee" {
        return Err(ValidationError::new(
            "Chargebee connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// List a page of event metadata.
pub struct ListEventsOperation(pub(crate) Arc<Client>);
impl Query for ListEventsOperation {
    type Input = ListEventsInput;
    type Output = EventPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListEvents::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "listEvents",
            "listed",
            page_path("events", input.limit, &input.offset),
            |root| {
                let (items, next_offset) = page(root, "event", event)?;
                Some(EventPage {
                    events: items,
                    next_offset,
                })
            },
        )
    }
}
/// Bind the listEvents query to its connection and branch targets.
pub fn new_list_events_step<I>(
    config: QueryStepConfig<I, ListEventsOperation>,
) -> Result<QueryStep<I, ListEventsOperation>, ValidationError> {
    if config.connection.provider != "chargebee" {
        return Err(ValidationError::new(
            "Chargebee connection provider differs",
        ));
    }
    QueryStep::new(config)
}
fn item_path(resource: &str, id: &str) -> Result<String, &'static str> {
    if id.is_empty()
        || id.len() > 50
        || !id
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'_' | b'-'))
    {
        return Err("Invalid Chargebee ID");
    }
    Ok(format!("/{resource}/{id}"))
}
fn page_path(resource: &str, limit: i64, offset: &str) -> Result<String, &'static str> {
    if !(0..=100).contains(&limit) || offset.len() > 1000 || offset.contains(['\r', '\n']) {
        return Err("Invalid Chargebee pagination");
    }
    let mut query = form_urlencoded::Serializer::new(String::new());
    if limit != 0 {
        query.append_pair("limit", &limit.to_string());
    }
    if !offset.is_empty() {
        query.append_pair("offset", offset);
    }
    let encoded = query.finish().replace('*', "%2A").replace("%7E", "~");
    Ok(if encoded.is_empty() {
        format!("/{resource}")
    } else {
        format!("/{resource}?{encoded}")
    })
}
fn identity(object: &ChargebeeFields, requested: &str) -> Option<String> {
    let id: String = object.optional("id").ok()??;
    (!id.is_empty() && (requested.is_empty() || requested == id)).then_some(id)
}
fn currency(object: &ChargebeeFields) -> Option<String> {
    let code: String = object.optional("currency_code").ok()??;
    (code.len() == 3).then_some(code)
}
fn subscription(object: &ChargebeeFields, requested: &str) -> Option<SubscriptionStatus> {
    let status: String = object.optional("status").ok()??;
    if status.trim().is_empty() {
        return None;
    }
    Some(SubscriptionStatus {
        id: identity(object, requested)?,
        currency_code: currency(object)?,
        status,
    })
}
fn customer(object: &ChargebeeFields, requested: &str) -> Option<CustomerIdentity> {
    Some(CustomerIdentity {
        id: identity(object, requested)?,
        email: object.optional("email").ok()?.unwrap_or_default(),
    })
}
fn invoice(object: &ChargebeeFields, requested: &str) -> Option<InvoiceStatus> {
    let status: String = object.optional("status").ok()??;
    if status.is_empty() {
        return None;
    }
    Some(InvoiceStatus {
        id: identity(object, requested)?,
        status,
        currency_code: currency(object)?,
        total: object.optional("total").ok()??,
    })
}
fn event(object: &ChargebeeFields, requested: &str) -> Option<EventSummary> {
    let event_type: String = object.optional("event_type").ok()??;
    let occurred_at: i64 = object.optional("occurred_at").ok()??;
    if event_type.is_empty() || occurred_at <= 0 {
        return None;
    }
    Some(EventSummary {
        id: identity(object, requested)?,
        event_type,
        occurred_at,
    })
}
fn page<T>(
    root: &ChargebeeFields,
    resource: &str,
    decode: fn(&ChargebeeFields, &str) -> Option<T>,
) -> Option<(Vec<T>, String)> {
    let wrappers: Vec<ChargebeeFields> = root.optional("list").ok()??;
    let items = wrappers
        .iter()
        .map(|wrapper| decode(&wrapper.optional(resource).ok()??, ""))
        .collect::<Option<_>>()?;
    Some((
        items,
        root.optional("next_offset").ok()?.unwrap_or_default(),
    ))
}
fn contains_credential(value: &Value, key: &str, basic: &str) -> bool {
    match value {
        Value::String(s) => s.contains(key) || s.contains(basic),
        Value::Array(a) => a.iter().any(|child| contains_credential(child, key, basic)),
        Value::Object(o) => o
            .values()
            .any(|child| contains_credential(child, key, basic)),
        _ => false,
    }
}
fn read<O: Default + Serialize>(
    client: &Client,
    call: &Call<'_>,
    operation: &str,
    branch: &str,
    path: Result<String, &'static str>,
    decode: impl FnOnce(&ChargebeeFields) -> Option<O>,
) -> QueryAttempt<O> {
    let fail = |id, kind, message: &str| {
        QueryAttempt::branch(
            id,
            O::default(),
            Receipt::default(),
            Some(Failure::new(kind, "chargebee", operation, message)),
        )
    };
    let retry = |kind, message, delay| {
        QueryAttempt::retry(Failure::new(kind, "chargebee", operation, message), delay)
    };
    let path = match path {
        Ok(path) => path,
        Err(message) => return fail("defect", FailureKind::Validation, message),
    };
    let token = match client.resolve_token(call) {
        Ok(key) => key,
        Err(message) => return fail("defect", FailureKind::Authentication, message),
    };
    let mut response = match client.send(&token, &path) {
        Ok(response) => response,
        Err(kind) => return retry(kind, "provider request failed", 0.0),
    };
    let status = response.status();
    match status {
        408 | 429 | 500.. => {
            let delay = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            return if status == 429 {
                retry(FailureKind::RateLimit, "provider rate limit", delay)
            } else {
                retry(
                    FailureKind::Availability,
                    "provider temporarily unavailable",
                    delay,
                )
            };
        }
        404 if branch == "found" => {
            return fail(
                "notFound",
                FailureKind::NotFound,
                "provider resource was not found",
            );
        }
        200 => {}
        _ => {
            return fail(
                "providerRejected",
                FailureKind::ProviderRejection,
                &format!("provider rejected HTTP {status}"),
            );
        }
    }
    let body = match providerhttp::read_bounded_body(&mut response, client.max_response_bytes) {
        Ok(body) => body,
        Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
            return fail(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "provider response exceeded configured limit",
            );
        }
        Err(_) => {
            return retry(
                FailureKind::Transport,
                "provider response was interrupted",
                0.0,
            );
        }
    };
    let document = String::from_utf8_lossy(&body);
    let output = serde_json::from_str::<ChargebeeFields>(&document)
        .ok()
        .and_then(|root| decode(&root));
    match output {
        Some(value) => {
            let projection = serde_json::to_value(&value).expect("Chargebee metadata serializes");
            if contains_credential(
                &projection,
                token.reveal(),
                &super::basic_payload(token.reveal()),
            ) {
                return fail(
                    "defect",
                    FailureKind::Authentication,
                    "provider returned the connection credential",
                );
            }
            QueryAttempt::branch(branch, value, Receipt::default(), None)
        }
        None => fail(
            "invalidResponse",
            FailureKind::Protocol,
            "provider returned unusable JSON",
        ),
    }
}
