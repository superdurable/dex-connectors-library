// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.facebookleadads;

import com.fasterxml.jackson.annotation.*;

/** LeadMetadata excludes form answers, which may contain sensitive personal data. */
public final class LeadMetadata {
    /** ID is the stable Meta lead ID. */
    @JsonProperty("id")
    public final String id;

    /** FormID identifies the originating lead form. */
    @JsonProperty("formId")
    public final String formId;

    /** AdID identifies the originating ad when present. */
    @JsonProperty("adId")
    public final String adId;

    /** CreatedTime is Meta's raw lead creation timestamp. */
    @JsonProperty("createdTime")
    public final String createdTime;

    /** Construct LeadMetadata from its wire fields. */
    @JsonCreator
    public LeadMetadata(
            @JsonProperty("id") String id,
            @JsonProperty("formId") String formId,
            @JsonProperty("adId") String adId,
            @JsonProperty("createdTime") String createdTime) {
        this.id = id == null ? "" : id;
        this.formId = formId == null ? "" : formId;
        this.adId = adId == null ? "" : adId;
        this.createdTime = createdTime == null ? "" : createdTime;
    }
}
