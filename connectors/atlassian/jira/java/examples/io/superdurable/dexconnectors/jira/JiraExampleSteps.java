// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;

final class JiraExampleSteps {
    private JiraExampleSteps() {}

    static StepOptions stepOptions(StepDefaults defaults) {
        return StepOptions.newBuilder().executeMethodTimeout(defaults.getExecuteMethodTimeout())
                .executeDurability(defaults.toDexStepDurability())
                .executeRetry(defaults.getExecuteRetry().toDexRetryPolicy(0)).build();
    }

    static <Input, Output> QueryResult<Output> run(Query<Input, Output> operation, Call call, Input input) {
        try {
            return ConnectorOperations.runQuery(operation, call, input);
        } catch (RetryException error) {
            throw ConnectorSteps.throwDexRetry(error);
        } catch (InterruptedException error) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Jira query was interrupted", error);
        }
    }

    static <Input, Output> MutationResult<Output> run(Mutation<Input, Output> operation, Call call, Input input) {
        try {
            return ConnectorOperations.runMutation(operation, call, input);
        } catch (RetryException error) {
            throw ConnectorSteps.throwDexRetry(error);
        } catch (InterruptedException error) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Jira mutation was interrupted", error);
        }
    }
}
