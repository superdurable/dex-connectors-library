// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.esign;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for ESign. */
public final class ESignSteps {
    private ESignSteps() {}

    /** Concrete Dex Step input for a GetSignFlowStatus result. */
    public static final class GetSignFlowStatusResult extends QueryResult<GetSignFlowStatusOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetSignFlowStatusResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetSignFlowStatusOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetSignFlowStatus query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetSignFlowStatusInput,
                            GetSignFlowStatusOutput,
                            GetSignFlowStatusResult>
                    newGetSignFlowStatusStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetSignFlowStatusInput, GetSignFlowStatusOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetSignFlowStatusInput> mapInput) {
        if (!"esign".equals(connection.getProvider())) {
            throw new IllegalArgumentException("ESign connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetSignFlowStatusResult::new);
    }
}
