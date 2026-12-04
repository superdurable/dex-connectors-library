// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fofa;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;

final class FofaExampleSteps {
    private FofaExampleSteps() {}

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
            throw new IllegalStateException("FOFA query was interrupted", error);
        }
    }

}
