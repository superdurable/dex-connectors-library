// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.greenhouse;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** One page of candidates in provider order. */
public final class CandidateProfilesPage {
    /** Candidate IDs and names on this page. */
    public final List<CandidateProfile> candidates;

    /** Opaque cursor for the next page, or empty on the last page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextCursor;

    /** Construct the CandidateProfilesPage for a Dex Flow. */
    @JsonCreator
    public CandidateProfilesPage(
            @JsonProperty("candidates") List<CandidateProfile> candidates,
            @JsonProperty("nextCursor") String nextCursor) {
        this.candidates = candidates;
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
