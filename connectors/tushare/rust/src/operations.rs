// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Look up one Chinese exchange trading date.
pub struct GetTradingDayOperation(pub(crate) Arc<Client>);
impl Query for GetTradingDayOperation {
    type Input = GetTradingDayInput;
    type Output = GetTradingDayOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetTradingDay::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "tushare", "getTradingDay", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                GetTradingDayOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "Tushare request failed"), delay);
        if !matches!(input.exchange.as_str(), "SSE" | "SZSE" | "BSE")
            || input.date.len() != 8
            || !input.date.bytes().all(|byte| byte.is_ascii_digit())
            || chrono::NaiveDate::parse_from_str(&input.date, "%Y%m%d").is_err()
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid Tushare calendar date",
            );
        }
        let token = match self.0.token(call) {
            Ok(token) => token,
            Err(kind) => return failed("defect", kind, "Tushare API key unavailable"),
        };
        let mut response = match self.0.lookup(input, token.reveal()) {
            Ok(response) => response,
            Err(kind) => return retry(kind, 0.0),
        };
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        if status == 429 {
            return retry(FailureKind::RateLimit, delay);
        }
        if status == 408 || status >= 500 {
            return retry(FailureKind::Availability, delay);
        }
        if status != 200 {
            return failed(
                "providerRejected",
                match status {
                    403 => FailureKind::Authorization,
                    401 => FailureKind::Authentication,
                    _ => FailureKind::ProviderRejection,
                },
                "Tushare rejected the lookup",
            );
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Response exceeded configured limit",
                );
            }
            Err(_) => return retry(FailureKind::Availability, 0.0),
        };
        let Some(response) = TradingCalendarResponse::decode(&body) else {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid trading calendar response",
            );
        };
        match response.code {
            2002 => failed(
                "providerRejected",
                FailureKind::Authorization,
                "Tushare calendar permission denied",
            ),
            429 => retry(FailureKind::RateLimit, delay),
            500..=599 => retry(FailureKind::Availability, delay),
            0 => match response.trading_day(input) {
                Ok(Some(output)) => QueryAttempt::branch("found", output, Receipt::default(), None),
                Ok(None) => failed("noData", FailureKind::NotFound, "No matching calendar date"),
                Err(()) => failed(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "Invalid trading calendar data",
                ),
            },
            _ => failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Tushare rejected the request",
            ),
        }
    }
}
/// Bind the getTradingDay Query to the provider connection and its branch targets.
pub fn new_get_trading_day_step<Input>(
    config: QueryStepConfig<Input, GetTradingDayOperation>,
) -> Result<QueryStep<Input, GetTradingDayOperation>, ValidationError> {
    if config.connection.provider != "tushare" {
        return Err(ValidationError::new("Tushare provider differs"));
    }
    QueryStep::new(config)
}

struct TradingCalendarResponse {
    code: i64,
    fields: Vec<Option<String>>,
    items: Vec<Option<Vec<Box<serde_json::value::RawValue>>>>,
}
impl TradingCalendarResponse {
    fn decode(body: &[u8]) -> Option<Self> {
        let wire: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
        let code = member(&wire, "code").ok()??;
        let data = member::<ProviderFields>(&wire, "data")
            .ok()?
            .unwrap_or_default();
        Some(Self {
            code,
            fields: member(&data, "fields").ok()?.unwrap_or_default(),
            items: member(&data, "items").ok()?.unwrap_or_default(),
        })
    }

    fn trading_day(&self, input: &GetTradingDayInput) -> Result<Option<GetTradingDayOutput>, ()> {
        if !self.fields.iter().map(Option::as_deref).eq([
            "exchange",
            "cal_date",
            "is_open",
            "pretrade_date",
        ]
        .map(Some))
        {
            return Err(());
        }
        if self.items.is_empty() {
            return Ok(None);
        }
        let [Some(row)] = self.items.as_slice() else {
            return Err(());
        };
        let [exchange, date, open, previous] = row.as_slice() else {
            return Err(());
        };
        let exchange: String = serde_json::from_str(exchange.get()).map_err(|_| ())?;
        let date: String = serde_json::from_str(date.get()).map_err(|_| ())?;
        let open = serde_json::from_str::<Option<i64>>(open.get())
            .map_err(|_| ())?
            .unwrap_or_default();
        let previous_trading_date = serde_json::from_str::<Option<String>>(previous.get())
            .map_err(|_| ())?
            .unwrap_or_default();
        if exchange != input.exchange
            || date != input.date
            || !matches!(open, 0 | 1)
            || (!previous_trading_date.is_empty() && previous_trading_date.len() != 8)
        {
            return Err(());
        }
        Ok(Some(GetTradingDayOutput {
            exchange,
            date,
            is_open: open == 1,
            previous_trading_date,
        }))
    }
}

fn member<T: serde::de::DeserializeOwned>(
    fields: &ProviderFields,
    name: &str,
) -> Result<Option<T>, serde_json::Error> {
    match fields.0.get(name) {
        Some(value) => serde_json::from_str(value.get()),
        None => Ok(None),
    }
}
