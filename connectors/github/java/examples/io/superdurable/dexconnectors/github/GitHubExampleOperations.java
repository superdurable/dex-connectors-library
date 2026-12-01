// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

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
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.StepDefaults;

final class GitHubExampleOperations {
    static final String CONNECTION_NAME = "github-public-reads";
    static final String ISSUES_CONNECTION_NAME = "github-repository-issues";
    static final String WRITE_CONNECTION_NAME = "github-issue-filing";

    private GitHubExampleOperations() {}

    static StepOptions stepOptions(StepDefaults defaults) {
        return StepOptions.newBuilder()
                .executeMethodTimeout(defaults.getExecuteMethodTimeout())
                .executeDurability(defaults.toDexStepDurability())
                .executeRetry(defaults.getExecuteRetry().toDexRetryPolicy(0))
                .build();
    }

    static <I, O> QueryResult<O> read(Context context, Query<I, O> operation, I input) {
        return read(context, operation, input, CONNECTION_NAME);
    }

    static <I, O> QueryResult<O> read(Context context, Query<I, O> operation, I input, String name) {
        Call call = Call.forStep(context, new ConnectionRef("github", name),
                operation.definition().getOperation(), 1);
        try {
            return ConnectorOperations.runQuery(operation, call, input);
        } catch (RetryException error) {
            throw ConnectorSteps.throwDexRetry(error);
        } catch (InterruptedException error) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("GitHub query was interrupted", error);
        }
    }

    static <I, O> MutationResult<O> write(Context context, Mutation<I, O> operation, I input) {
        Call call = Call.forStep(context, new ConnectionRef("github", WRITE_CONNECTION_NAME),
                operation.definition().getOperation(), operation.definition().getMaxSends());
        try {
            return ConnectorOperations.runMutation(operation, call, input);
        } catch (RetryException error) {
            throw ConnectorSteps.throwDexRetry(error);
        } catch (InterruptedException error) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("GitHub mutation was interrupted", error);
        }
    }

    static Rfc3339NanoTimestamp timestamp(String value) {
        return value == null ? null : Rfc3339NanoTimestamp.fromWire(value);
    }

    static long number(Long value) {
        return value == null ? 0 : value;
    }
}
