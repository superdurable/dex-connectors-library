// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Record identity and modification time returned by an update. */
public final class UpdateRecordOutput {
    /** Zoho CRM module API name. */
    public final String module;
    /** Record ID returned by the provider. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String id;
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
     * @param modifiedAt Modification time in RFC 3339 form, or empty if unavailable.
     * @param providerErrors Safe codes and identifiers from a provider rejection.
     */
    @JsonCreator
    public UpdateRecordOutput(
            @JsonProperty("module") String module,
            @JsonProperty("id") String id,
            @JsonProperty("modifiedAt") String modifiedAt,
            @JsonProperty("providerErrors") List<ProviderError> providerErrors) {
        this.module = module == null ? "" : module;
        this.id = id == null ? "" : id;
        this.modifiedAt = modifiedAt == null ? "" : modifiedAt;
        this.providerErrors = providerErrors == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(providerErrors));
    }
}
