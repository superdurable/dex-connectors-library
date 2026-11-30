// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, PaymentStatusResult, QueryPaymentStatusInput, generated_definitions,
    provider_fields::ProviderFields,
};
use base64::Engine;
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use openssl::{
    hash::{MessageDigest, hash},
    pkey::{Id, PKey},
    rsa::Rsa,
    sign::Signer,
};
use std::{sync::Arc, time::SystemTime};

/// Reads the authorized LianLianPay merchant account using application credentials.
pub struct QueryPaymentStatusOperation(pub(crate) Arc<Client>);
impl Query for QueryPaymentStatusOperation {
    type Input = QueryPaymentStatusInput;
    type Output = PaymentStatusResult;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::QueryPaymentStatus::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.0.payment_status(call, input) {
            Ok(payment) => QueryAttempt::branch("found", payment, Receipt::default(), None),
            Err(LianLianPayFailure::Retry(kind, delay)) => QueryAttempt::retry(
                Failure::new(
                    kind,
                    "lianlianpay",
                    "queryPaymentStatus",
                    "LianLianPay payment status query requires another attempt",
                ),
                delay,
            ),
            Err(LianLianPayFailure::Branch(branch, kind)) => QueryAttempt::branch(
                branch,
                PaymentStatusResult::default(),
                Receipt::default(),
                Some(Failure::new(
                    kind,
                    "lianlianpay",
                    "queryPaymentStatus",
                    "LianLianPay payment status query could not be completed",
                )),
            ),
        }
    }
}
/// Bind queryPaymentStatus to its typed Step input and branches.
pub fn new_query_payment_status_step<I>(
    config: QueryStepConfig<I, QueryPaymentStatusOperation>,
) -> Result<QueryStep<I, QueryPaymentStatusOperation>, ValidationError> {
    if config.connection.provider != "lianlianpay" {
        return Err(ValidationError::new(
            "LianLianPay connection provider differs",
        ));
    }
    QueryStep::new(config)
}
enum LianLianPayFailure {
    Retry(FailureKind, f64),
    Branch(&'static str, FailureKind),
}
impl LianLianPayFailure {
    fn protocol() -> Self {
        Self::Branch("invalidResponse", FailureKind::Protocol)
    }
    fn transport() -> Self {
        Self::Retry(FailureKind::Availability, 0.0)
    }
    fn invalid_credentials() -> Self {
        Self::Branch("defect", FailureKind::Authentication)
    }
}
impl Client {
    fn payment_status(
        &self,
        call: &Call<'_>,
        input: &QueryPaymentStatusInput,
    ) -> Result<PaymentStatusResult, LianLianPayFailure> {
        if input.merchant_order_id.is_empty()
            || input.merchant_order_id.len() > 32
            || !input
                .merchant_order_id
                .bytes()
                .all(|b| (33..=126).contains(&b))
        {
            return Err(LianLianPayFailure::Branch(
                "defect",
                FailureKind::Validation,
            ));
        }
        let keys = self
            .credentials
            .resolve(call)
            .map_err(|_| LianLianPayFailure::invalid_credentials())?;
        if !(16..=18).contains(&keys.merchant_id.len())
            || !keys.merchant_id.bytes().all(|b| b.is_ascii_digit())
        {
            return Err(LianLianPayFailure::invalid_credentials());
        }
        let body =
            serde_json::json!({"mch_id":keys.merchant_id,"txn_seqno":input.merchant_order_id})
                .to_string()
                .replace('&', "\\u0026")
                .replace('<', "\\u003c")
                .replace('>', "\\u003e");
        let signature = sign_request(keys.private_key.reveal(), body.as_bytes())
            .ok_or_else(LianLianPayFailure::invalid_credentials)?;
        let instant = chrono::DateTime::from_timestamp_millis((self.timestamp_millis)())
            .ok_or_else(LianLianPayFailure::transport)?;
        let timestamp = instant
            .with_timezone(
                &chrono::FixedOffset::east_opt(8 * 3600).expect("UTC+8 is a valid offset"),
            )
            .format("%Y%m%d%H%M%S")
            .to_string();
        let request = ProviderHttpRequest::new(
            "POST",
            format!("{}/query/mch/v1/accp/txn/order-query", self.base_url),
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/json;charset=utf-8")
        .header("Mch_id", &keys.merchant_id)
        .header("Signature-Type", "RSA")
        .header("Signature-Data", signature)
        .header("Timestamp", timestamp)
        .body(body.into_bytes());
        let mut response = self
            .http
            .send_traced(&request)
            .map_err(|_| LianLianPayFailure::transport())?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        match response.status() {
            200 => {}
            429 => return Err(LianLianPayFailure::Retry(FailureKind::RateLimit, delay)),
            408 | 500.. => return Err(LianLianPayFailure::Retry(FailureKind::Availability, delay)),
            _ => {}
        }
        let bytes = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|error| match error {
                ProviderHttpError::BodyTooLarge(_) => {
                    LianLianPayFailure::Branch("invalidResponse", FailureKind::ResponseTooLarge)
                }
                _ => LianLianPayFailure::transport(),
            })?;
        if response.status() != 200 {
            let kind = match response.status() {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                400 | 404 | 412 => FailureKind::Validation,
                _ => FailureKind::ProviderRejection,
            };
            return Err(LianLianPayFailure::Branch("providerRejected", kind));
        }
        let wire: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(&bytes))
            .map_err(|_| LianLianPayFailure::protocol())?;
        let string = |key: &str| {
            wire.optional::<String>(key)
                .map(Option::unwrap_or_default)
                .ok_or_else(LianLianPayFailure::protocol)
        };
        let code = string("ret_code")?;
        let order = string("txn_seqno")?;
        let status = string("txn_status")?;
        if code.is_empty() {
            return Err(LianLianPayFailure::protocol());
        }
        if code != "0000" {
            return Err(LianLianPayFailure::Branch(
                "providerRejected",
                FailureKind::ProviderRejection,
            ));
        }
        if order != input.merchant_order_id
            || !matches!(
                status.as_str(),
                "SUCCESS" | "FAILURE" | "PROCESSING" | "CLOSED" | "CANCEL"
            )
        {
            return Err(LianLianPayFailure::protocol());
        }
        Ok(PaymentStatusResult {
            merchant_order_id: order,
            status,
        })
    }
}
fn sign_request(pem: &str, body: &[u8]) -> Option<String> {
    if pem.len() > 16384 {
        return None;
    }
    let text = pem.trim();
    let (label, pkcs1) = if text.starts_with("-----BEGIN RSA PRIVATE KEY-----") {
        ("RSA PRIVATE KEY", true)
    } else {
        ("PRIVATE KEY", false)
    };
    let encoded = text
        .strip_prefix(&format!("-----BEGIN {label}-----"))?
        .strip_suffix(&format!("-----END {label}-----"))?;
    let der = base64::engine::general_purpose::STANDARD
        .decode(encoded.split_ascii_whitespace().collect::<String>())
        .ok()?;
    let key = if pkcs1 {
        PKey::from_rsa(Rsa::private_key_from_der(&der).ok()?).ok()?
    } else {
        PKey::private_key_from_pkcs8(&der).ok()?
    };
    if key.id() != Id::RSA || !key.rsa().ok()?.check_key().ok()? {
        return None;
    }
    let first = hash(MessageDigest::md5(), body).ok()?;
    let hex = first.iter().map(|b| format!("{b:02x}")).collect::<String>();
    let mut signer = Signer::new(MessageDigest::md5(), &key).ok()?;
    let bytes = signer.sign_oneshot_to_vec(hex.as_bytes()).ok()?;
    Some(base64::engine::general_purpose::STANDARD.encode(bytes))
}
