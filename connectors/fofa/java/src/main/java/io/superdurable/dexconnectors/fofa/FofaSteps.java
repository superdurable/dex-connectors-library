// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fofa;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Typed Dex Step factories for FOFA. */
public final class FofaSteps {
    private FofaSteps() {}

    /** The routed searchDomainAssets result. */
    public static final class SearchDomainAssetsResult extends QueryResult<SearchDomainAssetsOutput> {
        /**
         * Restore the routed result from Dex.
         *
         * @param branch selected operation branch
         * @param value decoded operation output
         * @param receipt provider observation associated with the call
         * @param failure classified failure when the branch carries one
         */
        @JsonCreator
        public SearchDomainAssetsResult(@JsonProperty("branch") String branch, @JsonProperty("value") SearchDomainAssetsOutput value,
                @JsonProperty("receipt") Receipt receipt, @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the searchDomainAssets query to an application Step and FOFA connection.
     *
     * @param <Input> application Step input type
     * @param stepType stable application Step name
     * @param inputType application Step input class
     * @param annotations Flow Definition metadata
     * @param operation FOFA Query bound to a client
     * @param connection named FOFA connection
     * @param mapInput maps application input to the FOFA request
     * @return a builder for the Step's result branches and overrides
     */
    public static <Input> QueryStep.ConfigBuilder<Input, SearchDomainAssetsInput, SearchDomainAssetsOutput, SearchDomainAssetsResult>
            newSearchDomainAssetsStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<SearchDomainAssetsInput, SearchDomainAssetsOutput> operation, ConnectionRef connection, Function<Input, SearchDomainAssetsInput> mapInput) {
        if (!"fofa".equals(connection.getProvider())) throw new IllegalArgumentException("FOFA provider differs");
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, SearchDomainAssetsResult::new);
    }

}
