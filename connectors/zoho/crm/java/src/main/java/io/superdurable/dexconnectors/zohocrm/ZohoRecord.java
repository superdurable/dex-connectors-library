// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

/** One Zoho CRM record with fields in their provider JSON types. */
public final class ZohoRecord {
    /** Module API name. */
    public final String module;
    /** Numeric record ID. */
    public final String id;
    /** Record fields by Zoho CRM API name. */
    public final Map<String, JsonNode> fields;

    /**
     * Construct this value from its record fields.
     *
     * @param module Module API name.
     * @param id Numeric record ID.
     * @param fields Record fields by Zoho CRM API name.
     */
    @JsonCreator
    public ZohoRecord(
            @JsonProperty("module") String module,
            @JsonProperty("id") String id,
            @JsonProperty("fields") Map<String, JsonNode> fields) {
        this.module = module == null ? "" : module;
        this.id = id == null ? "" : id;
        this.fields = fields == null ? Collections.emptyMap()
                : Collections.unmodifiableMap(new LinkedHashMap<>(fields));
    }
}
