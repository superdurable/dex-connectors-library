// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.yuandian;

import com.fasterxml.jackson.annotation.*;

/** Public registration facts returned by Yuandian. */
public final class GetCompanyProfileOutput {
    /** Provider company identifier. */
    public final String companyID;

    /** Registered company name. */
    public final String name;

    /** Company registration status. */
    public final String registrationStatus;

    /** Unified social credit code. */
    public final String creditCode;

    /** Industry classification. */
    public final String industry;

    /** Registered organization type. */
    public final String companyType;

    /** Construct the public company profile. */
    @JsonCreator
    public GetCompanyProfileOutput(
            @JsonProperty("companyID") String companyID,
            @JsonProperty("name") String name,
            @JsonProperty("registrationStatus") String registrationStatus,
            @JsonProperty("creditCode") String creditCode,
            @JsonProperty("industry") String industry,
            @JsonProperty("companyType") String companyType) {
        this.companyID = companyID;
        this.name = name;
        this.registrationStatus = registrationStatus;
        this.creditCode = creditCode;
        this.industry = industry;
        this.companyType = companyType;
    }
}
