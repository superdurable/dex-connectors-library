// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rabbitmq;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for RabbitMQ. */
public final class RabbitMQSteps {
    private RabbitMQSteps() {}

    /** Concrete Dex Step input for a GetQueueMetrics result. */
    public static final class GetQueueMetricsResult extends QueryResult<QueueMetrics> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetQueueMetricsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") QueueMetrics value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetQueueMetrics query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetQueueMetricsInput, QueueMetrics, GetQueueMetricsResult>
                    newGetQueueMetricsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetQueueMetricsInput, QueueMetrics> operation,
                            ConnectionRef connection,
                            Function<I, GetQueueMetricsInput> mapInput) {
        if (!"rabbitmq".equals(connection.getProvider())) {
            throw new IllegalArgumentException("RabbitMQ connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetQueueMetricsResult::new);
    }

    /** Concrete Dex Step input for a PublishMessage result. */
    public static final class PublishMessageResult extends MutationResult<PublishedMessage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public PublishMessageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") PublishedMessage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the PublishMessage mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<
                            I, PublishMessageInput, PublishedMessage, PublishMessageResult>
                    newPublishMessageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<PublishMessageInput, PublishedMessage> operation,
                            ConnectionRef connection,
                            Function<I, PublishMessageInput> mapInput) {
        if (!"rabbitmq".equals(connection.getProvider())) {
            throw new IllegalArgumentException("RabbitMQ connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                PublishMessageResult::new);
    }
}
