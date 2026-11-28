// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tianyancha;

import com.fasterxml.jackson.annotation.*;

/** Public registration facts returned by Tianyancha. */
public final class GetCompanyProfileOutput {
    /** Provider company identifier. */
    public final long companyID;

    /** Registered company name. */
    public final String name;

    /** Company registration status. */
    public final String registrationStatus;

    /** Unified social credit code. */
    public final String creditCode;

    /** Industry classification. */
    public final String industry;

    /** Registered capital including currency. */
    public final String registeredCapital;

    /** Registered organization type. */
    public final String companyType;

    /** Construct the public company profile. */
    @JsonCreator
    public GetCompanyProfileOutput(
            @JsonProperty("companyID") long companyID,
            @JsonProperty("name") String name,
            @JsonProperty("registrationStatus") String registrationStatus,
            @JsonProperty("creditCode") String creditCode,
            @JsonProperty("industry") String industry,
            @JsonProperty("registeredCapital") String registeredCapital,
            @JsonProperty("companyType") String companyType) {
        this.companyID = companyID;
        this.name = name;
        this.registrationStatus = registrationStatus;
        this.creditCode = creditCode;
        this.industry = industry;
        this.registeredCapital = registeredCapital;
        this.companyType = companyType;
    }
}
