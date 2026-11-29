// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kf5;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for KF5. */
public final class KF5Steps {
    private KF5Steps() {}

    /** Concrete Dex Step input for a GetTicket result. */
    public static final class GetTicketResult extends QueryResult<GetTicketOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetTicketResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetTicketOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetTicket query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetTicketInput, GetTicketOutput, GetTicketResult>
                    newGetTicketStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetTicketInput, GetTicketOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetTicketInput> mapInput) {
        if (!"kf5".equals(connection.getProvider())) {
            throw new IllegalArgumentException("KF5 connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetTicketResult::new);
    }
}
