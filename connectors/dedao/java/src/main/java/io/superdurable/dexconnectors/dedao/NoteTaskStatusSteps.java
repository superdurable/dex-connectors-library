// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dedao;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Dedao. */
public final class NoteTaskStatusSteps {
    private NoteTaskStatusSteps() {}

    /** Concrete Dex Step input for a GetNoteTaskStatus result. */
    public static final class GetNoteTaskStatusResult extends QueryResult<GetNoteTaskStatusOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetNoteTaskStatusResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetNoteTaskStatusOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetNoteTaskStatus query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetNoteTaskStatusInput,
                            GetNoteTaskStatusOutput,
                            GetNoteTaskStatusResult>
                    newGetNoteTaskStatusStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetNoteTaskStatusInput, GetNoteTaskStatusOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetNoteTaskStatusInput> mapInput) {
        if (!"dedao".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Dedao connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetNoteTaskStatusResult::new);
    }
}
