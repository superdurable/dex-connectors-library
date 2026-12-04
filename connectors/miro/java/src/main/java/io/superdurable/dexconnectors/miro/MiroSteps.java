// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;
import io.superdurable.dexconnectors.sdk.QueryStep;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.StepAnnotations;
import java.util.function.Function;

/** Typed Dex Step factories for Miro. */
public final class MiroSteps {
    private MiroSteps() {}

    /**
     * Build a GetBoard Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Miro query
     * @param connection the Miro connection used by this Step
     * @param mapInput the mapping from Step input to query input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> QueryStep.ConfigBuilder<Input, GetBoardInput, BoardMetadata, GetBoardResult>
            newGetBoardStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<GetBoardInput, BoardMetadata> operation, ConnectionRef connection,
                    Function<Input, GetBoardInput> mapInput) {
        if (!"miro".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Miro connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                GetBoardResult::new);
    }

    /** Typed Dex result from GetBoard. */
    public static final class GetBoardResult extends QueryResult<BoardMetadata> {
        /**
         * Reconstruct the recorded query result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the query receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public GetBoardResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") BoardMetadata value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a ListBoards Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Miro query
     * @param connection the Miro connection used by this Step
     * @param mapInput the mapping from Step input to query input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> QueryStep.ConfigBuilder<Input, ListBoardsInput, BoardsPage, ListBoardsResult>
            newListBoardsStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<ListBoardsInput, BoardsPage> operation, ConnectionRef connection,
                    Function<Input, ListBoardsInput> mapInput) {
        if (!"miro".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Miro connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                ListBoardsResult::new);
    }

    /** Typed Dex result from ListBoards. */
    public static final class ListBoardsResult extends QueryResult<BoardsPage> {
        /**
         * Reconstruct the recorded query result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the query receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public ListBoardsResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") BoardsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a ListBoardItems Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Miro query
     * @param connection the Miro connection used by this Step
     * @param mapInput the mapping from Step input to query input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> QueryStep.ConfigBuilder<Input, ListBoardItemsInput, BoardItemsPage, ListBoardItemsResult>
            newListBoardItemsStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<ListBoardItemsInput, BoardItemsPage> operation, ConnectionRef connection,
                    Function<Input, ListBoardItemsInput> mapInput) {
        if (!"miro".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Miro connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                ListBoardItemsResult::new);
    }

    /** Typed Dex result from ListBoardItems. */
    public static final class ListBoardItemsResult extends QueryResult<BoardItemsPage> {
        /**
         * Reconstruct the recorded query result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the query receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public ListBoardItemsResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") BoardItemsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a GetBoardItem Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Miro query
     * @param connection the Miro connection used by this Step
     * @param mapInput the mapping from Step input to query input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> QueryStep.ConfigBuilder<Input, GetBoardItemInput, BoardItemMetadata, GetBoardItemResult>
            newGetBoardItemStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<GetBoardItemInput, BoardItemMetadata> operation, ConnectionRef connection,
                    Function<Input, GetBoardItemInput> mapInput) {
        if (!"miro".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Miro connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                GetBoardItemResult::new);
    }

    /** Typed Dex result from GetBoardItem. */
    public static final class GetBoardItemResult extends QueryResult<BoardItemMetadata> {
        /**
         * Reconstruct the recorded query result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the query receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public GetBoardItemResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") BoardItemMetadata value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a ListBoardMembers Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Miro query
     * @param connection the Miro connection used by this Step
     * @param mapInput the mapping from Step input to query input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> QueryStep.ConfigBuilder<Input, ListBoardMembersInput, BoardMembersPage, ListBoardMembersResult>
            newListBoardMembersStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<ListBoardMembersInput, BoardMembersPage> operation, ConnectionRef connection,
                    Function<Input, ListBoardMembersInput> mapInput) {
        if (!"miro".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Miro connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                ListBoardMembersResult::new);
    }

    /** Typed Dex result from ListBoardMembers. */
    public static final class ListBoardMembersResult extends QueryResult<BoardMembersPage> {
        /**
         * Reconstruct the recorded query result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the query receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public ListBoardMembersResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") BoardMembersPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }
}
