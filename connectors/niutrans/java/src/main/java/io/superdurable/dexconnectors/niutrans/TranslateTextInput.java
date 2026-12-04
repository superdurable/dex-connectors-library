// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.niutrans;

import com.fasterxml.jackson.annotation.*;

/** Text and language selection for NiuTrans. */
public final class TranslateTextInput {
    /** Source text, up to 1000 Unicode code points. */
    public final String text;

    /** Provider source language code. */
    public final String from;

    /** Provider target language code. */
    public final String to;

    /** Construct this translation request. */
    @JsonCreator
    public TranslateTextInput(
            @JsonProperty("text") String text,
            @JsonProperty("from") String from,
            @JsonProperty("to") String to) {
        this.text = text == null ? "" : text;
        this.from = from == null ? "" : from;
        this.to = to == null ? "" : to;
    }
}
