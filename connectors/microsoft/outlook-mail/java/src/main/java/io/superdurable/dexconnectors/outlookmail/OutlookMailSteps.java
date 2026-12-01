// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationResult;
import io.superdurable.dexconnectors.sdk.MutationStep;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;
import io.superdurable.dexconnectors.sdk.QueryStep;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.StepAnnotations;
import java.util.function.Function;

/** Typed Dex Step factories for Outlook Mail. */
public final class OutlookMailSteps {
    private OutlookMailSteps() {}

    /**
     * Build a SearchMessages Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Outlook Mail query
     * @param connection the Outlook Mail connection used by this Step
     * @param mapInput the mapping from Step input to query input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> QueryStep.ConfigBuilder<Input, SearchMessagesInput, SearchMessagesOutput, SearchMessagesResult>
            newSearchMessagesStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<SearchMessagesInput, SearchMessagesOutput> operation, ConnectionRef connection,
                    Function<Input, SearchMessagesInput> mapInput) {
        if (!OutlookMailClient.PROVIDER.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Outlook Mail connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                SearchMessagesResult::new);
    }

    /** Typed Dex result from SearchMessages. */
    public static final class SearchMessagesResult extends QueryResult<SearchMessagesOutput> {
        /**
         * Reconstruct the recorded query result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the query receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public SearchMessagesResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") SearchMessagesOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a GetMessage Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Outlook Mail query
     * @param connection the Outlook Mail connection used by this Step
     * @param mapInput the mapping from Step input to query input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> QueryStep.ConfigBuilder<Input, GetMessageInput, Message, GetMessageResult>
            newGetMessageStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<GetMessageInput, Message> operation, ConnectionRef connection,
                    Function<Input, GetMessageInput> mapInput) {
        if (!OutlookMailClient.PROVIDER.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Outlook Mail connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                GetMessageResult::new);
    }

    /** Typed Dex result from GetMessage. */
    public static final class GetMessageResult extends QueryResult<Message> {
        /**
         * Reconstruct the recorded query result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the query receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public GetMessageResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") Message value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a MoveMessage Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Outlook Mail mutation
     * @param connection the Outlook Mail connection used by this Step
     * @param mapInput the mapping from Step input to mutation input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> MutationStep.ConfigBuilder<Input, MoveMessageInput, MovedMessage, MoveMessageResult>
            newMoveMessageStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Mutation<MoveMessageInput, MovedMessage> operation, ConnectionRef connection,
                    Function<Input, MoveMessageInput> mapInput) {
        if (!OutlookMailClient.PROVIDER.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Outlook Mail connection provider differs");
        }
        return MutationStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                MoveMessageResult::new);
    }

    /** Typed Dex result from MoveMessage. */
    public static final class MoveMessageResult extends MutationResult<MovedMessage> {
        /**
         * Reconstruct the recorded mutation result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the mutation receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public MoveMessageResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") MovedMessage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a SetMessageFlags Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Outlook Mail mutation
     * @param connection the Outlook Mail connection used by this Step
     * @param mapInput the mapping from Step input to mutation input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> MutationStep.ConfigBuilder<Input, SetMessageFlagsInput, MessageFlags, SetMessageFlagsResult>
            newSetMessageFlagsStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Mutation<SetMessageFlagsInput, MessageFlags> operation, ConnectionRef connection,
                    Function<Input, SetMessageFlagsInput> mapInput) {
        if (!OutlookMailClient.PROVIDER.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Outlook Mail connection provider differs");
        }
        return MutationStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                SetMessageFlagsResult::new);
    }

    /** Typed Dex result from SetMessageFlags. */
    public static final class SetMessageFlagsResult extends MutationResult<MessageFlags> {
        /**
         * Reconstruct the recorded mutation result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the mutation receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public SetMessageFlagsResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") MessageFlags value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a SendMessage Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Outlook Mail mutation
     * @param connection the Outlook Mail connection used by this Step
     * @param mapInput the mapping from Step input to mutation input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> MutationStep.ConfigBuilder<Input, SendMessageInput, SentMessage, SendMessageResult>
            newSendMessageStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Mutation<SendMessageInput, SentMessage> operation, ConnectionRef connection,
                    Function<Input, SendMessageInput> mapInput) {
        if (!OutlookMailClient.PROVIDER.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Outlook Mail connection provider differs");
        }
        return MutationStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                SendMessageResult::new);
    }

    /** Typed Dex result from SendMessage. */
    public static final class SendMessageResult extends MutationResult<SentMessage> {
        /**
         * Reconstruct the recorded mutation result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the mutation receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public SendMessageResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") SentMessage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a ReplyToMessage Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Outlook Mail mutation
     * @param connection the Outlook Mail connection used by this Step
     * @param mapInput the mapping from Step input to mutation input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> MutationStep.ConfigBuilder<Input, ReplyToMessageInput, SentMessage, ReplyToMessageResult>
            newReplyToMessageStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Mutation<ReplyToMessageInput, SentMessage> operation, ConnectionRef connection,
                    Function<Input, ReplyToMessageInput> mapInput) {
        if (!OutlookMailClient.PROVIDER.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Outlook Mail connection provider differs");
        }
        return MutationStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                ReplyToMessageResult::new);
    }

    /** Typed Dex result from ReplyToMessage. */
    public static final class ReplyToMessageResult extends MutationResult<SentMessage> {
        /**
         * Reconstruct the recorded mutation result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the mutation receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public ReplyToMessageResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") SentMessage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }
}
