// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.suxin;

import com.fasterxml.jackson.annotation.*;

/** Public metadata for one organization accessible to the Suxin API user. */
public final class OrganizationSummary {
    /** Provider-assigned numeric identifier, preserved as text. */
    public final String id;

    /** Organization display name. */
    public final String name;

    /** Company or self-employed entity classification. */
    public final String entityType;

    /** Provider verification status. */
    public final String certifyStatus;

    /** Construct an organization summary from the four public fields. */
    @JsonCreator
    public OrganizationSummary(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("entityType") String entityType,
            @JsonProperty("certifyStatus") String certifyStatus) {
        this.id = id;
        this.name = name;
        this.entityType = entityType;
        this.certifyStatus = certifyStatus;
    }
}
