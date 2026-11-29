// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.apifox;

import com.fasterxml.jackson.annotation.*;

/** Input to the getProjectAPISummary query. */
public final class GetProjectAPISummaryInput {
    /** Positive decimal project identifier from Apifox project settings. */
    public final String projectID;

    /** Construct the GetProjectAPISummaryInput wire value. */
    @JsonCreator
    public GetProjectAPISummaryInput(@JsonProperty("projectID") String projectID) {
        this.projectID = projectID == null ? "" : projectID;
    }
}
