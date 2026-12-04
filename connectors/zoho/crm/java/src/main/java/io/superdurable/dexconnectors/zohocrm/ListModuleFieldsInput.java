// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Read field metadata for one Zoho CRM module. */
public final class ListModuleFieldsInput {
    /** Module API name. */
    public final String module;

    /**
     * Construct this value from its record fields.
     *
     * @param module Module API name.
     */
    @JsonCreator
    public ListModuleFieldsInput(
            @JsonProperty("module") String module) {
        this.module = module == null ? "" : module;
    }
}
