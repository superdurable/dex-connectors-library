// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Record identity and timestamps returned by an upsert. */
public final class UpsertRecordOutput {
    /** Zoho CRM module API name. */
    public final String module;
    /** Record ID returned by the provider. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String id;
    /** Whether the answered attempt inserted the record. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isCreated;
    /** Duplicate-check field matched by the answered attempt, or empty. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String duplicateField;
    /** Creation time in RFC 3339 form, or empty when unavailable. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String createdAt;
    /** Modification time in RFC 3339 form, or empty if unavailable. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String modifiedAt;
    /** Safe codes and identifiers from a provider rejection. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<ProviderError> providerErrors;

    /**
     * Construct this value from its Zoho CRM fields.
     *
     * @param module Zoho CRM module API name.
     * @param id Record ID returned by the provider.
     * @param isCreated Whether the answered attempt inserted the record.
     * @param duplicateField Duplicate-check field matched by the answered attempt, or empty.
     * @param createdAt Creation time in RFC 3339 form, or empty when unavailable.
     * @param modifiedAt Modification time in RFC 3339 form, or empty if unavailable.
     * @param providerErrors Safe codes and identifiers from a provider rejection.
     */
    @JsonCreator
    public UpsertRecordOutput(
            @JsonProperty("module") String module,
            @JsonProperty("id") String id,
            @JsonProperty("isCreated") boolean isCreated,
            @JsonProperty("duplicateField") String duplicateField,
            @JsonProperty("createdAt") String createdAt,
            @JsonProperty("modifiedAt") String modifiedAt,
            @JsonProperty("providerErrors") List<ProviderError> providerErrors) {
        this.module = module == null ? "" : module;
        this.id = id == null ? "" : id;
        this.isCreated = isCreated;
        this.duplicateField = duplicateField == null ? "" : duplicateField;
        this.createdAt = createdAt == null ? "" : createdAt;
        this.modifiedAt = modifiedAt == null ? "" : modifiedAt;
        this.providerErrors = providerErrors == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(providerErrors));
    }
}
