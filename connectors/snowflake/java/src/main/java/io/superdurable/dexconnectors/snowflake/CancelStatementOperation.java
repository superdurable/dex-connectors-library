// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.snowflake;


import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;

final class CancelStatementOperation
        extends StatementMutation<CancelStatementInput, StatementCancellation> {
    private static final MutationDefinition DEFINITION =
            SnowflakeClient.definition("cancelStatement", MutationDefinition.class);

    CancelStatementOperation(SnowflakeClient client) {
        super(client, "cancelStatement", new StatementCancellation(""));
    }

    public MutationDefinition definition() {
        return DEFINITION;
    }

    public MutationAttempt<StatementCancellation> invoke(Call call, CancelStatementInput input)
            throws InterruptedException {
        if (input == null || !HANDLE.matcher(input.statementHandle).matches())
            return failed(
                    "defect",
                    FailureKind.VALIDATION,
                    "statementHandle must be the UUID-shaped handle submitStatement returned",
                    Receipt.empty());
        String path =
                "/api/v2/statements/"
                        + input.statementHandle
                        + "/cancel?requestId="
                        + call.getIdempotencyKey();
        return post(call, path, "{}".getBytes(StandardCharsets.US_ASCII), input.statementHandle);
    }

    MutationAttempt<StatementCancellation> classify(
            Call call, ProviderHttpResponse response, String handle) {
        return statusOutcome(call, response, handle, new StatementCancellation(handle));
    }
}
