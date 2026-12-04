// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gowu;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Gowu. */
public final class GowuSteps {
    private GowuSteps() {}

    /** Concrete Dex Step input for a GetAccessClient result. */
    public static final class GetAccessClientResult extends QueryResult<AccessClientResult> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetAccessClientResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AccessClientResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetAccessClient query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, GetAccessClientInput, AccessClientResult, GetAccessClientResult>
                    newGetAccessClientStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetAccessClientInput, AccessClientResult> operation,
                            ConnectionRef connection,
                            Function<I, GetAccessClientInput> mapInput) {
        if (!"gowu".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Gowu connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetAccessClientResult::new);
    }
}
