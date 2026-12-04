// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Text and language selection for NiuTrans.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TranslateTextInput {
    /// Source text, up to 1000 Unicode code points.
    pub text: String,
    /// Provider source language code.
    pub from: String,
    /// Provider target language code.
    pub to: String,
}

/// Translation returned by NiuTrans.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TranslateTextOutput {
    /// Translated text returned by NiuTrans.
    pub translated_text: String,
}
