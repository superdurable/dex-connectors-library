// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zego;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Zego. */
public final class ZegoSteps {
    private ZegoSteps() {}

    /** Concrete Dex Step input for a GetRoomUserCount result. */
    public static final class GetRoomUserCountResult extends QueryResult<GetRoomUserCountOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetRoomUserCountResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetRoomUserCountOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetRoomUserCount query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetRoomUserCountInput,
                            GetRoomUserCountOutput,
                            GetRoomUserCountResult>
                    newGetRoomUserCountStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetRoomUserCountInput, GetRoomUserCountOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetRoomUserCountInput> mapInput) {
        if (!"zego".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Zego connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetRoomUserCountResult::new);
    }
}
