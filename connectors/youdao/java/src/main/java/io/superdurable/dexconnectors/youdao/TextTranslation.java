// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.youdao;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** Translation returned by Youdao. */
public final class TextTranslation {
    /** Translations returned in provider order. */
    public final List<String> translation;

    /** Requested source language. */
    public final String sourceLanguage;

    /** Requested target language. */
    public final String targetLanguage;

    /** Construct this translation result. */
    @JsonCreator
    public TextTranslation(
            @JsonProperty("translation") List<String> translation,
            @JsonProperty("sourceLanguage") String sourceLanguage,
            @JsonProperty("targetLanguage") String targetLanguage) {
        this.translation = translation;
        this.sourceLanguage = sourceLanguage == null ? "" : sourceLanguage;
        this.targetLanguage = targetLanguage == null ? "" : targetLanguage;
    }
}
