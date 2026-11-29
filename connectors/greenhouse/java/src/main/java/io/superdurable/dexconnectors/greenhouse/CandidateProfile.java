// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.greenhouse;

import com.fasterxml.jackson.annotation.*;

/** Selected candidate identity fields from Harvest. */
public final class CandidateProfile {
    /** Positive Harvest candidate identifier. */
    public final long id;

    /** Given name, or empty when missing. */
    public final String firstName;

    /** Family name, or empty when missing. */
    public final String lastName;

    /** Construct the CandidateProfile for a Dex Flow. */
    @JsonCreator
    public CandidateProfile(
            @JsonProperty("id") long id,
            @JsonProperty("firstName") String firstName,
            @JsonProperty("lastName") String lastName) {
        this.id = id;
        this.firstName = firstName;
        this.lastName = lastName;
    }
}
