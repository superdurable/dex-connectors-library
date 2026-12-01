// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Set named field values of one record. */
public final class UpdateRecordInput {
    /** Zoho CRM module API name. */
    public final String module;
    /** Numeric record ID. */
    public final String recordId;
    /** Field API names and their JSON values. JSON null clears a field. */
    public final Map<String, JsonNode> fields;
    /** Optional explicit list of workflow, approval, or blueprint. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> triggers;
    /** True to skip all Zoho CRM automation for this write. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean shouldSkipAutomation;

    /**
     * Construct this value from its Zoho CRM fields.
     *
     * @param module Zoho CRM module API name.
     * @param recordId Numeric record ID.
     * @param fields Field API names and their JSON values. JSON null clears a field.
     * @param triggers Optional explicit list of workflow, approval, or blueprint.
     * @param shouldSkipAutomation True to skip all Zoho CRM automation for this write.
     */
    @JsonCreator
    public UpdateRecordInput(
            @JsonProperty("module") String module,
            @JsonProperty("recordId") String recordId,
            @JsonProperty("fields") Map<String, JsonNode> fields,
            @JsonProperty("triggers") List<String> triggers,
            @JsonProperty("shouldSkipAutomation") boolean shouldSkipAutomation) {
        this.module = module == null ? "" : module;
        this.recordId = recordId == null ? "" : recordId;
        this.fields = fields == null ? Collections.emptyMap()
                : Collections.unmodifiableMap(new LinkedHashMap<>(fields));
        this.triggers = triggers == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(triggers));
        this.shouldSkipAutomation = shouldSkipAutomation;
    }
}
