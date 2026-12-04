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

/** Create or update one record by its duplicate-check field values. */
public final class UpsertRecordInput {
    /** Zoho CRM module API name. */
    public final String module;
    /** One to three populated fields used to identify the existing record. */
    public final List<String> duplicateCheckFields;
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
     * @param duplicateCheckFields One to three populated fields used to identify the existing record.
     * @param fields Field API names and their JSON values. JSON null clears a field.
     * @param triggers Optional explicit list of workflow, approval, or blueprint.
     * @param shouldSkipAutomation True to skip all Zoho CRM automation for this write.
     */
    @JsonCreator
    public UpsertRecordInput(
            @JsonProperty("module") String module,
            @JsonProperty("duplicateCheckFields") List<String> duplicateCheckFields,
            @JsonProperty("fields") Map<String, JsonNode> fields,
            @JsonProperty("triggers") List<String> triggers,
            @JsonProperty("shouldSkipAutomation") boolean shouldSkipAutomation) {
        this.module = module == null ? "" : module;
        this.duplicateCheckFields = duplicateCheckFields == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(duplicateCheckFields));
        this.fields = fields == null ? Collections.emptyMap()
                : Collections.unmodifiableMap(new LinkedHashMap<>(fields));
        this.triggers = triggers == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(triggers));
        this.shouldSkipAutomation = shouldSkipAutomation;
    }
}
