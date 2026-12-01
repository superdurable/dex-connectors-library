// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::FailureKind;

/// Shared classification of a text-generation provider error before a Query attempt is returned.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ErrorOutcome {
    /// Repeat the request under the Step retry policy.
    Retry(FailureKind),
    /// Select the providerRejected branch with the given failure kind.
    ProviderRejected(FailureKind),
    /// Select blocked with a content-policy finish reason.
    Blocked,
    /// Select invalidResponse for a protocol violation.
    InvalidResponse,
}

impl ErrorOutcome {
    /// Classify a non-success HTTP status when no dialect-specific error rule matched it.
    pub fn from_http_status(status: u16) -> Self {
        match status {
            429 => Self::Retry(FailureKind::RateLimit),
            408 | 500 | 502.. => Self::Retry(FailureKind::Availability),
            401 => Self::ProviderRejected(FailureKind::Authentication),
            402 => Self::ProviderRejected(FailureKind::QuotaExhausted),
            403 => Self::ProviderRejected(FailureKind::Authorization),
            404 => Self::ProviderRejected(FailureKind::NotFound),
            409 => Self::ProviderRejected(FailureKind::Conflict),
            300..=399 => Self::InvalidResponse,
            _ => Self::ProviderRejected(FailureKind::ProviderRejection),
        }
    }
}
