// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Text and language selection for Youdao.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TranslateTextInput {
    /// Source text, up to 5000 Unicode code points.
    pub text: String,
    /// Provider source language code.
    pub source_language: String,
    /// Provider target language code.
    pub target_language: String,
}

/// Translation returned by Youdao.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TextTranslation {
    /// Translations returned in provider order.
    pub translation: Vec<String>,
    /// Requested source language.
    pub source_language: String,
    /// Requested target language.
    pub target_language: String,
}
