// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Zoho CRM provider error code and safe identifying details. */
public final class ProviderError {
    /** Stable provider error code. */
    public final String code;
    /** Field API name or lookup path associated with the error, or empty. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String field;
    /** Duplicate record ID, or empty. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String duplicateRecordId;

    /**
     * Construct this value from its Zoho CRM fields.
     *
     * @param code Stable provider error code.
     * @param field Field API name or lookup path associated with the error, or empty.
     * @param duplicateRecordId Duplicate record ID, or empty.
     */
    @JsonCreator
    public ProviderError(
            @JsonProperty("code") String code,
            @JsonProperty("field") String field,
            @JsonProperty("duplicateRecordId") String duplicateRecordId) {
        this.code = code == null ? "" : code;
        this.field = field == null ? "" : field;
        this.duplicateRecordId = duplicateRecordId == null ? "" : duplicateRecordId;
    }
}
