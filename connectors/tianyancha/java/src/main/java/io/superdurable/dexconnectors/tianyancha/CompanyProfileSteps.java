// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tianyancha;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Tianyancha. */
public final class CompanyProfileSteps {
    private CompanyProfileSteps() {}

    /** Concrete Dex Step input for a GetCompanyProfile result. */
    public static final class GetCompanyProfileResult extends QueryResult<GetCompanyProfileOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetCompanyProfileResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetCompanyProfileOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetCompanyProfile query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetCompanyProfileInput,
                            GetCompanyProfileOutput,
                            GetCompanyProfileResult>
                    newGetCompanyProfileStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetCompanyProfileInput, GetCompanyProfileOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetCompanyProfileInput> mapInput) {
        if (!"tianyancha".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Tianyancha connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetCompanyProfileResult::new);
    }
}
