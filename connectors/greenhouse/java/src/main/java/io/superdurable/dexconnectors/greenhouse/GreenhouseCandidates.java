// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.greenhouse;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Greenhouse. */
public final class GreenhouseCandidates {
    private GreenhouseCandidates() {}

    /** Concrete Dex Step input for a GetCandidate result. */
    public static final class GetCandidateResult extends QueryResult<CandidateProfile> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetCandidateResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CandidateProfile value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetCandidate query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetCandidateInput, CandidateProfile, GetCandidateResult>
                    newGetCandidateStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetCandidateInput, CandidateProfile> operation,
                            ConnectionRef connection,
                            Function<I, GetCandidateInput> mapInput) {
        if (!"greenhouse".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Greenhouse connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetCandidateResult::new);
    }

    /** Concrete Dex Step input for a ListCandidates result. */
    public static final class ListCandidatesResult extends QueryResult<CandidateProfilesPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListCandidatesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CandidateProfilesPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListCandidates query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListCandidatesInput, CandidateProfilesPage, ListCandidatesResult>
                    newListCandidatesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListCandidatesInput, CandidateProfilesPage> operation,
                            ConnectionRef connection,
                            Function<I, ListCandidatesInput> mapInput) {
        if (!"greenhouse".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Greenhouse connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListCandidatesResult::new);
    }
}
