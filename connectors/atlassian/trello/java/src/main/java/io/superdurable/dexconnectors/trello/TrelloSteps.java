// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Typed Dex Step factories for Trello operations. */
public final class TrelloSteps {
    private TrelloSteps() {}

    /** Routed Trello getCard result. */
    public static final class GetCardResult extends QueryResult<Card> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public GetCardResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Card value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind getCard to the supplied Trello connection and application Step identity. */
    public static <I> QueryStep.ConfigBuilder<I, GetCardInput, Card, GetCardResult> newGetCardStep(
            String stepType,
            Class<I> inputType,
            StepAnnotations annotations,
            Query<GetCardInput, Card> query,
            ConnectionRef connection,
            Function<I, GetCardInput> mapInput) {
        requireProvider(connection);
        return QueryStep.newConfig(
                stepType, inputType, annotations, query, connection, mapInput, GetCardResult::new);
    }

    /** Routed Trello listCards result. */
    public static final class ListCardsResult extends QueryResult<ListCardsOutput> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public ListCardsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListCardsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind listCards to the supplied Trello connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListCardsInput, ListCardsOutput, ListCardsResult>
                    newListCardsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListCardsInput, ListCardsOutput> query,
                            ConnectionRef connection,
                            Function<I, ListCardsInput> mapInput) {
        requireProvider(connection);
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                ListCardsResult::new);
    }

    /** Routed Trello createCard result. */
    public static final class CreateCardResult extends MutationResult<CreateCardOutput> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public CreateCardResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CreateCardOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind createCard to the supplied Trello connection and application Step identity. */
    public static <I>
            MutationStep.ConfigBuilder<I, CreateCardInput, CreateCardOutput, CreateCardResult>
                    newCreateCardStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CreateCardInput, CreateCardOutput> mutation,
                            ConnectionRef connection,
                            Function<I, CreateCardInput> mapInput) {
        requireProvider(connection);
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                mutation,
                connection,
                mapInput,
                CreateCardResult::new);
    }

    /** Routed Trello updateCard result. */
    public static final class UpdateCardResult extends MutationResult<UpdateCardOutput> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public UpdateCardResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") UpdateCardOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind updateCard to the supplied Trello connection and application Step identity. */
    public static <I>
            MutationStep.ConfigBuilder<I, UpdateCardInput, UpdateCardOutput, UpdateCardResult>
                    newUpdateCardStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<UpdateCardInput, UpdateCardOutput> mutation,
                            ConnectionRef connection,
                            Function<I, UpdateCardInput> mapInput) {
        requireProvider(connection);
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                mutation,
                connection,
                mapInput,
                UpdateCardResult::new);
    }

    /** Routed Trello addComment result. */
    public static final class AddCommentResult extends MutationResult<AddCommentOutput> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public AddCommentResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AddCommentOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind addComment to the supplied Trello connection and application Step identity. */
    public static <I>
            MutationStep.ConfigBuilder<I, AddCommentInput, AddCommentOutput, AddCommentResult>
                    newAddCommentStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<AddCommentInput, AddCommentOutput> mutation,
                            ConnectionRef connection,
                            Function<I, AddCommentInput> mapInput) {
        requireProvider(connection);
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                mutation,
                connection,
                mapInput,
                AddCommentResult::new);
    }

    private static void requireProvider(ConnectionRef connection) {
        if (!"trello".equals(connection.getProvider()))
            throw new IllegalArgumentException("Trello connection provider differs");
    }
}
