// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.baishancloud;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for BaishanCloud. */
public final class BaishanCloudSteps {
    private BaishanCloudSteps() {}

    /** Concrete Dex Step input for a DescribeDomain result. */
    public static final class DescribeDomainResult extends QueryResult<DomainDetail> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DescribeDomainResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DomainDetail value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DescribeDomain query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, DescribeDomainInput, DomainDetail, DescribeDomainResult>
                    newDescribeDomainStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<DescribeDomainInput, DomainDetail> operation,
                            ConnectionRef connection,
                            Function<I, DescribeDomainInput> mapInput) {
        if (!"baishancloud".equals(connection.getProvider())) {
            throw new IllegalArgumentException("BaishanCloud connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DescribeDomainResult::new);
    }
}
