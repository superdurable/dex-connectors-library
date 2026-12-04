// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select a single Chinese calendar date.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct GetHolidayStatusInput {
    /// Gregorian date in YYYY-MM-DD format.
    pub date: String,
}

/// TianAPI holiday and workday classifications.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetHolidayStatusOutput {
    /// The requested date.
    pub date: String,
    /// Zero for a workday, one for a holiday, two for a weekend, three for a makeup workday.
    pub day_code: i32,
    /// One for a rest day and zero for a working day.
    pub is_not_work: i32,
}
