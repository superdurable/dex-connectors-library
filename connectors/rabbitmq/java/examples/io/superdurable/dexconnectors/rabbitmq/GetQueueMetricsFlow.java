// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rabbitmq;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.rabbitmq.RabbitMQSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Inspect the queue counters and state. */
public final class GetQueueMetricsFlow implements Flow<GetQueueMetricsInput> {
    private final QueryStep<
                    GetQueueMetricsInput, GetQueueMetricsInput, QueueMetrics, GetQueueMetricsResult>
            query;
    private final ReturnQueueMetrics complete = new ReturnQueueMetrics();

    /** Bind the RabbitMQ operation when the Worker registers this Flow. */
    public GetQueueMetricsFlow(Query<GetQueueMetricsInput, QueueMetrics> operation) {
        query =
                new QueryStep<
                        GetQueueMetricsInput,
                        GetQueueMetricsInput,
                        QueueMetrics,
                        GetQueueMetricsResult>(
                        RabbitMQSteps.newGetQueueMetricsStep(
                                        "GetQueueMetrics",
                                        GetQueueMetricsInput.class,
                                        new StepAnnotations(
                                                "rabbitmq",
                                                "RabbitMQ",
                                                "Inspect the queue counters and state."),
                                        operation,
                                        new ConnectionRef("rabbitmq", "rabbitmq"),
                                        input -> input)
                                .branch("found", ReturnQueueMetrics.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaRabbitMQGetQueueMetrics";
    }

    @Override
    public StepList<GetQueueMetricsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:rabbitmq group-label:"RabbitMQ"
    // dex:explanation text:"Return the selected RabbitMQ result."
    public static final class ReturnQueueMetrics implements Step<GetQueueMetricsResult> {
        @Override
        public Class<GetQueueMetricsResult> getInputType() {
            return GetQueueMetricsResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetQueueMetricsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
