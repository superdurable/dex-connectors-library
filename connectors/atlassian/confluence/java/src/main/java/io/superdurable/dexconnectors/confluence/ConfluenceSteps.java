// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Typed Dex Step factories for Confluence Cloud. */
public final class ConfluenceSteps {
    private ConfluenceSteps() {}

    /** The routed searchPages result. */
    public static final class SearchPagesResult extends QueryResult<SearchPagesOutput> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public SearchPagesResult(@JsonProperty("branch") String branch, @JsonProperty("value") SearchPagesOutput value,
                @JsonProperty("receipt") Receipt receipt, @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the searchPages query to an application Step and Atlassian connection. */
    public static <Input> QueryStep.ConfigBuilder<Input, SearchPagesInput, SearchPagesOutput, SearchPagesResult>
            newSearchPagesStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<SearchPagesInput, SearchPagesOutput> operation, ConnectionRef connection, Function<Input, SearchPagesInput> mapInput) {
        if (!"atlassian".equals(connection.getProvider())) throw new IllegalArgumentException("Confluence provider differs");
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, SearchPagesResult::new);
    }

    /** The routed getPage result. */
    public static final class GetPageResult extends QueryResult<Page> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public GetPageResult(@JsonProperty("branch") String branch, @JsonProperty("value") Page value,
                @JsonProperty("receipt") Receipt receipt, @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the getPage query to an application Step and Atlassian connection. */
    public static <Input> QueryStep.ConfigBuilder<Input, GetPageInput, Page, GetPageResult>
            newGetPageStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<GetPageInput, Page> operation, ConnectionRef connection, Function<Input, GetPageInput> mapInput) {
        if (!"atlassian".equals(connection.getProvider())) throw new IllegalArgumentException("Confluence provider differs");
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, GetPageResult::new);
    }
}
