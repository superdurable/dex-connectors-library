// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qichacha;

import com.fasterxml.jackson.annotation.*;

/** Values returned by GetEnterpriseBasicDetails. */
public final class GetEnterpriseBasicDetailsOutput {
    /** Registered enterprise name. */
    public final String name;

    /** Unified social credit code when available. */
    public final String creditCode;

    /** Provider registration status. */
    public final String registrationStatus;

    /** Restore the output fields from the provider result. */
    @JsonCreator
    public GetEnterpriseBasicDetailsOutput(
            @JsonProperty("name") String name,
            @JsonProperty("creditCode") String creditCode,
            @JsonProperty("registrationStatus") String registrationStatus) {
        this.name = name == null ? "" : name;
        this.creditCode = creditCode == null ? "" : creditCode;
        this.registrationStatus = registrationStatus == null ? "" : registrationStatus;
    }
}
