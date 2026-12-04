// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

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

final class CalendarExampleOperations {
    static final String CONNECTION_NAME = "google-calendar-scheduler";

    private CalendarExampleOperations() {}

    static StepOptions stepOptions(StepDefaults defaults) {
        return StepOptions.newBuilder()
                .executeMethodTimeout(defaults.getExecuteMethodTimeout())
                .executeDurability(defaults.toDexStepDurability())
                .executeRetry(defaults.getExecuteRetry().toDexRetryPolicy(0))
                .build();
    }

    static <I, O> QueryResult<O> read(Context context, Query<I, O> operation, I input) {
        Call call = Call.forStep(context, new ConnectionRef("google", CONNECTION_NAME),
                operation.definition().getOperation(), 1);
        try {
            return ConnectorOperations.runQuery(operation, call, input);
        } catch (RetryException error) {
            throw ConnectorSteps.throwDexRetry(error);
        } catch (InterruptedException error) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Google Calendar query was interrupted", error);
        }
    }

    static <I, O> MutationResult<O> write(Context context, Mutation<I, O> operation, I input) {
        Call call = Call.forStep(context, new ConnectionRef("google", CONNECTION_NAME),
                operation.definition().getOperation(), operation.definition().getMaxSends());
        try {
            return ConnectorOperations.runMutation(operation, call, input);
        } catch (RetryException error) {
            throw ConnectorSteps.throwDexRetry(error);
        } catch (InterruptedException error) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Google Calendar mutation was interrupted", error);
        }
    }
}
