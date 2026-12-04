// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.youdao;

import com.fasterxml.jackson.annotation.*;

/** Text and language selection for Youdao. */
public final class TranslateTextInput {
    /** Source text, up to 5000 Unicode code points. */
    public final String text;

    /** Provider source language code. */
    public final String sourceLanguage;

    /** Provider target language code. */
    public final String targetLanguage;

    /** Construct this translation request. */
    @JsonCreator
    public TranslateTextInput(
            @JsonProperty("text") String text,
            @JsonProperty("sourceLanguage") String sourceLanguage,
            @JsonProperty("targetLanguage") String targetLanguage) {
        this.text = text == null ? "" : text;
        this.sourceLanguage = sourceLanguage == null ? "" : sourceLanguage;
        this.targetLanguage = targetLanguage == null ? "" : targetLanguage;
    }
}
