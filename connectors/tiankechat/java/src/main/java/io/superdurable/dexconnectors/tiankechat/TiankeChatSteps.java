// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tiankechat;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for TiankeChat. */
public final class TiankeChatSteps {
    private TiankeChatSteps() {}

    /** Concrete Dex Step input for a ListKnowledgeEntries result. */
    public static final class KnowledgePageResult extends QueryResult<ListKnowledgeEntriesOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public KnowledgePageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListKnowledgeEntriesOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the ListKnowledgeEntries query to a named connection and configure its branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListKnowledgeEntriesInput,
                            ListKnowledgeEntriesOutput,
                            KnowledgePageResult>
                    newListKnowledgeEntriesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListKnowledgeEntriesInput, ListKnowledgeEntriesOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListKnowledgeEntriesInput> mapInput) {
        if (!"tiankechat".equals(connection.getProvider())) {
            throw new IllegalArgumentException("TiankeChat connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                KnowledgePageResult::new);
    }
}
