// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Typed Dex Step factories for Pinterest board, section, and Pin queries. */
public final class PinterestSteps {
    private PinterestSteps() {}

    /** Concrete Step input for the getBoard result and its route. */
    public static final class GetBoardResult extends QueryResult<Board> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public GetBoardResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Board value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind getBoard to the supplied Pinterest connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetBoardInput, Board, GetBoardResult> newGetBoardStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetBoardInput, Board> query,
                    ConnectionRef connection,
                    Function<I, GetBoardInput> mapInput) {
        if (!"pinterest".equals(connection.getProvider()))
            throw new IllegalArgumentException("Pinterest connection provider differs");
        return QueryStep.newConfig(
                stepType, inputType, annotations, query, connection, mapInput, GetBoardResult::new);
    }

    /** Concrete Step input for the getPin result and its route. */
    public static final class GetPinResult extends QueryResult<Pin> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public GetPinResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Pin value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind getPin to the supplied Pinterest connection and application Step identity. */
    public static <I> QueryStep.ConfigBuilder<I, GetPinInput, Pin, GetPinResult> newGetPinStep(
            String stepType,
            Class<I> inputType,
            StepAnnotations annotations,
            Query<GetPinInput, Pin> query,
            ConnectionRef connection,
            Function<I, GetPinInput> mapInput) {
        if (!"pinterest".equals(connection.getProvider()))
            throw new IllegalArgumentException("Pinterest connection provider differs");
        return QueryStep.newConfig(
                stepType, inputType, annotations, query, connection, mapInput, GetPinResult::new);
    }

    /** Concrete Step input for the listBoards result and its route. */
    public static final class ListBoardsResult extends QueryResult<BoardsPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public ListBoardsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") BoardsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind listBoards to the supplied Pinterest connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListBoardsInput, BoardsPage, ListBoardsResult>
                    newListBoardsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListBoardsInput, BoardsPage> query,
                            ConnectionRef connection,
                            Function<I, ListBoardsInput> mapInput) {
        if (!"pinterest".equals(connection.getProvider()))
            throw new IllegalArgumentException("Pinterest connection provider differs");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                ListBoardsResult::new);
    }

    /** Concrete Step input for the listBoardPins result and its route. */
    public static final class ListBoardPinsResult extends QueryResult<PinsPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public ListBoardPinsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") PinsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind listBoardPins to the supplied Pinterest connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListBoardPinsInput, PinsPage, ListBoardPinsResult>
                    newListBoardPinsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListBoardPinsInput, PinsPage> query,
                            ConnectionRef connection,
                            Function<I, ListBoardPinsInput> mapInput) {
        if (!"pinterest".equals(connection.getProvider()))
            throw new IllegalArgumentException("Pinterest connection provider differs");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                ListBoardPinsResult::new);
    }

    /** Concrete Step input for the listBoardSections result and its route. */
    public static final class ListBoardSectionsResult extends QueryResult<BoardSectionsPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public ListBoardSectionsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") BoardSectionsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind listBoardSections to the supplied Pinterest connection and application Step identity.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListBoardSectionsInput, BoardSectionsPage, ListBoardSectionsResult>
                    newListBoardSectionsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListBoardSectionsInput, BoardSectionsPage> query,
                            ConnectionRef connection,
                            Function<I, ListBoardSectionsInput> mapInput) {
        if (!"pinterest".equals(connection.getProvider()))
            throw new IllegalArgumentException("Pinterest connection provider differs");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                ListBoardSectionsResult::new);
    }

    /** Concrete Step input for the listBoardSectionPins result and its route. */
    public static final class ListBoardSectionPinsResult extends QueryResult<PinsPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public ListBoardSectionPinsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") PinsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind listBoardSectionPins to the supplied Pinterest connection and application Step identity.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListBoardSectionPinsInput, PinsPage, ListBoardSectionPinsResult>
                    newListBoardSectionPinsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListBoardSectionPinsInput, PinsPage> query,
                            ConnectionRef connection,
                            Function<I, ListBoardSectionPinsInput> mapInput) {
        if (!"pinterest".equals(connection.getProvider()))
            throw new IllegalArgumentException("Pinterest connection provider differs");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                ListBoardSectionPinsResult::new);
    }

    /** Concrete Step input for the listPins result and its route. */
    public static final class ListPinsResult extends QueryResult<PinsPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public ListPinsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") PinsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind listPins to the supplied Pinterest connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListPinsInput, PinsPage, ListPinsResult> newListPinsStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<ListPinsInput, PinsPage> query,
                    ConnectionRef connection,
                    Function<I, ListPinsInput> mapInput) {
        if (!"pinterest".equals(connection.getProvider()))
            throw new IllegalArgumentException("Pinterest connection provider differs");
        return QueryStep.newConfig(
                stepType, inputType, annotations, query, connection, mapInput, ListPinsResult::new);
    }
}
