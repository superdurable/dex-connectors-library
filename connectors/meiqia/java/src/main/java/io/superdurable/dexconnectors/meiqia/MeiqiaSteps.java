// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.meiqia;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Meiqia. */
public final class MeiqiaSteps {
    private MeiqiaSteps() {}

    /** Concrete Dex Step input for a GetConversation result. */
    public static final class GetConversationResult extends QueryResult<GetConversationOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetConversationResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetConversationOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetConversation query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, GetConversationInput, GetConversationOutput, GetConversationResult>
                    newGetConversationStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetConversationInput, GetConversationOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetConversationInput> mapInput) {
        if (!"meiqia".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Meiqia connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetConversationResult::new);
    }
}
