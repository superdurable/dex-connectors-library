// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import io.superdurable.dex.Context;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.ConnectorOperations;
import io.superdurable.dexconnectors.sdk.ConnectorSteps;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;
import io.superdurable.dexconnectors.sdk.RetryException;
import io.superdurable.dexconnectors.sdk.StepDefaults;

final class NotionExampleReads {
    static final String CONNECTION_NAME = "notion-workspace";

    private NotionExampleReads() {}

    static StepOptions stepOptions(Query<?, ?> operation) {
        StepDefaults defaults = operation.definition().getStepDefaults();
        return StepOptions.newBuilder().executeMethodTimeout(defaults.getExecuteMethodTimeout())
                .executeDurability(defaults.toDexStepDurability())
                .executeRetry(defaults.getExecuteRetry().toDexRetryPolicy(0)).build();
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
}
