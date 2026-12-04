// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Replacement for one Asana custom field. Supply exactly one typed value. */
public final class CustomFieldValueInput {
    /** Decimal custom field GID. */
    @JsonProperty("customFieldId")
    public final String customFieldId;

    /** Text value, including the empty string. */
    @JsonProperty("text")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final String text;

    /** Finite number for a numeric field. */
    @JsonProperty("number")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Double number;

    /** Selected enum option GID. */
    @JsonProperty("enumOptionId")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String enumOptionId;

    /** Up to fifty selected option IDs. An empty list clears the selection. */
    @JsonProperty("multiEnumOptionIds")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final List<String> multiEnumOptionIds;

    /** Construct CustomFieldValueInput from its wire fields. */
    @JsonCreator
    public CustomFieldValueInput(
            @JsonProperty("customFieldId") String customFieldId,
            @JsonProperty("text") String text,
            @JsonProperty("number") Double number,
            @JsonProperty("enumOptionId") String enumOptionId,
            @JsonProperty("multiEnumOptionIds") List<String> multiEnumOptionIds) {
        this.customFieldId = customFieldId == null ? "" : customFieldId;
        this.text = text;
        this.number = number;
        this.enumOptionId = enumOptionId == null ? "" : enumOptionId;
        this.multiEnumOptionIds =
                multiEnumOptionIds == null
                        ? null
                        : Collections.unmodifiableList(new ArrayList<>(multiEnumOptionIds));
    }
}
