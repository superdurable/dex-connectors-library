// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Read one record by ID from a Zoho CRM module. */
public final class GetRecordInput {
    /** Module API name. */
    public final String module;
    /** Numeric record ID. */
    public final String recordId;
    /** Field API names, or an empty list to return every field. */
    public final List<String> fields;

    /**
     * Construct this value from its record fields.
     *
     * @param module Module API name.
     * @param recordId Numeric record ID.
     * @param fields Field API names, or an empty list to return every field.
     */
    @JsonCreator
    public GetRecordInput(
            @JsonProperty("module") String module,
            @JsonProperty("recordId") String recordId,
            @JsonProperty("fields") List<String> fields) {
        this.module = module == null ? "" : module;
        this.recordId = recordId == null ? "" : recordId;
        this.fields = fields == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(fields));
    }
}
