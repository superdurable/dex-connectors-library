// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import io.superdurable.dex.Context;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.ConnectorOperations;
import io.superdurable.dexconnectors.sdk.ConnectorSteps;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationResult;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;
import io.superdurable.dexconnectors.sdk.RetryException;
import io.superdurable.dexconnectors.sdk.StepDefaults;

final class NotionExampleOperations {
    static final String CONNECTION_NAME = "notion-workspace";

    private NotionExampleOperations() {}

    static StepOptions stepOptions(StepDefaults defaults) {
        StepOptions.Builder options = StepOptions.newBuilder().executeMethodTimeout(defaults.getExecuteMethodTimeout())
                .executeDurability(defaults.toDexStepDurability())
                .executeRetry(defaults.getExecuteRetry().toDexRetryPolicy(0));
        if (!defaults.getHeartbeatTimeout().isZero()) options.heartbeatTimeout(defaults.getHeartbeatTimeout());
        return options.build();
    }

    static <I, O> QueryResult<O> read(Context context, Query<I, O> operation, I input) {
        Call call = Call.forStep(context, new ConnectionRef("notion", CONNECTION_NAME),
                operation.definition().getOperation(), 1);
        try {
            return ConnectorOperations.runQuery(operation, call, input);
        } catch (RetryException retry) {
            throw ConnectorSteps.throwDexRetry(retry);
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Notion read was interrupted", interrupted);
        }
    }

    static <I, O> MutationResult<O> write(Context context, Mutation<I, O> operation, I input) {
        Call call = Call.forStep(context, new ConnectionRef("notion", CONNECTION_NAME),
                operation.definition().getOperation(), operation.definition().getMaxSends());
        try {
            return ConnectorOperations.runMutation(operation, call, input);
        } catch (RetryException retry) {
            throw ConnectorSteps.throwDexRetry(retry);
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Notion write was interrupted", interrupted);
        }
    }
}
