// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qichacha;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Qichacha. */
public final class EnterpriseDetailsSteps {
    private EnterpriseDetailsSteps() {}

    /** Concrete Dex Step input for a GetEnterpriseBasicDetails result. */
    public static final class GetEnterpriseBasicDetailsResult
            extends QueryResult<GetEnterpriseBasicDetailsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetEnterpriseBasicDetailsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetEnterpriseBasicDetailsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the GetEnterpriseBasicDetails query to a named connection and configure its branch
     * targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetEnterpriseBasicDetailsInput,
                            GetEnterpriseBasicDetailsOutput,
                            GetEnterpriseBasicDetailsResult>
                    newGetEnterpriseBasicDetailsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetEnterpriseBasicDetailsInput, GetEnterpriseBasicDetailsOutput>
                                    operation,
                            ConnectionRef connection,
                            Function<I, GetEnterpriseBasicDetailsInput> mapInput) {
        if (!"qichacha".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Qichacha connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetEnterpriseBasicDetailsResult::new);
    }
}
