// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.niutrans;

import com.fasterxml.jackson.annotation.*;

/** Translation returned by NiuTrans. */
public final class TranslateTextOutput {
    /** Translated text returned by NiuTrans. */
    public final String translatedText;

    /** Construct this translation result. */
    @JsonCreator
    public TranslateTextOutput(@JsonProperty("translatedText") String translatedText) {
        this.translatedText = translatedText == null ? "" : translatedText;
    }
}
