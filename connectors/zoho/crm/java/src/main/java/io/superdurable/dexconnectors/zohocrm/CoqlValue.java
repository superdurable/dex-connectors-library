// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Typed value in a COQL condition. */
public final class CoqlValue {
    /** Value kind such as text, textList, number, boolean, date, dateTime, recordId, or recordIdList. */
    public final String kind;
    /** Scalar text or the decimal or time literal. */
    public final String text;
    /** Entries of a text or record ID list. */
    public final List<String> texts;
    /** Checkbox value used by the boolean kind. */
    @JsonProperty("boolean")
    public final boolean booleanValue;

    /**
     * Construct the query input.
     *
     * @param kind Value kind such as text, textList, number, boolean, date, dateTime, recordId, or recordIdList.
     * @param text Scalar text or the decimal or time literal.
     * @param texts Entries of a text or record ID list.
     * @param booleanValue Checkbox value used by the boolean kind.
     */
    @JsonCreator
    public CoqlValue(
            @JsonProperty("kind") String kind,
            @JsonProperty("text") String text,
            @JsonProperty("texts") List<String> texts,
            @JsonProperty("boolean") boolean booleanValue) {
        this.kind = kind == null ? "" : kind;
        this.text = text == null ? "" : text;
        this.texts = texts == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(texts));
        this.booleanValue = booleanValue;
    }
}
