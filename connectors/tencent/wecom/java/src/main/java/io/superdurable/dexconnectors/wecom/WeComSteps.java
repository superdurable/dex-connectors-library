// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for WeCom. */
public final class WeComSteps {
    private WeComSteps() {}

    /** Concrete Dex Step input for a SendGroupRobotMessage result. */
    public static final class SendGroupRobotMessageResult
            extends MutationResult<SentGroupRobotMessage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SendGroupRobotMessageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SentGroupRobotMessage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the SendGroupRobotMessage mutation to a named connection and configure its branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            SendGroupRobotMessageInput,
                            SentGroupRobotMessage,
                            SendGroupRobotMessageResult>
                    newSendGroupRobotMessageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SendGroupRobotMessageInput, SentGroupRobotMessage> operation,
                            ConnectionRef connection,
                            Function<I, SendGroupRobotMessageInput> mapInput) {
        if (!"wecom".equals(connection.getProvider())) {
            throw new IllegalArgumentException("WeCom connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SendGroupRobotMessageResult::new);
    }

    /** Concrete Dex Step input for a SendApplicationMessage result. */
    public static final class SendApplicationMessageResult
            extends MutationResult<SentApplicationMessage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SendApplicationMessageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SentApplicationMessage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the SendApplicationMessage mutation to a named connection and configure its branch
     * targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<
                            I,
                            SendApplicationMessageInput,
                            SentApplicationMessage,
                            SendApplicationMessageResult>
                    newSendApplicationMessageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<SendApplicationMessageInput, SentApplicationMessage> operation,
                            ConnectionRef connection,
                            Function<I, SendApplicationMessageInput> mapInput) {
        if (!"wecom".equals(connection.getProvider())) {
            throw new IllegalArgumentException("WeCom connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SendApplicationMessageResult::new);
    }
}
