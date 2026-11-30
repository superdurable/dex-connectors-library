// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.vivo;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Vivo. */
public final class VivoSteps {
    private VivoSteps() {}

    /** Concrete Dex Step input for a GetOnlineVersion result. */
    public static final class GetOnlineVersionResult extends QueryResult<GetOnlineVersionOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetOnlineVersionResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetOnlineVersionOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetOnlineVersion query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetOnlineVersionInput,
                            GetOnlineVersionOutput,
                            GetOnlineVersionResult>
                    newGetOnlineVersionStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetOnlineVersionInput, GetOnlineVersionOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetOnlineVersionInput> mapInput) {
        if (!"vivo".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Vivo connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetOnlineVersionResult::new);
    }
}
