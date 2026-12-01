// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

import io.superdurable.dex.BlobCache;
import io.superdurable.dex.BlobCacheConfig;
import io.superdurable.dex.Context;
import io.superdurable.dex.Registry;
import io.superdurable.dex.StepOptions;
import io.superdurable.dex.Worker;
import io.superdurable.dex.WorkerOptions;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.ConnectorOperations;
import io.superdurable.dexconnectors.sdk.ConnectorSteps;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationResult;
import io.superdurable.dexconnectors.sdk.RetryException;
import io.superdurable.dexconnectors.sdk.StepDefaults;
import java.nio.file.Files;
import java.util.Arrays;

/** Runs the repeat-safe refund insert and fenced daily total examples. */
public final class RefundWriteWorker {
    static final String CONNECTION_NAME = LookupRefundFlow.CONNECTION_NAME;

    private RefundWriteWorker() {}

    /** Start a Worker using the hosted project's named SQL Server connection. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            SqlServerClient connector = SqlServerClient.fromProject(storage.load(), CONNECTION_NAME);
            Registry registry = new Registry(Arrays.asList(new RecordRefundFlow(connector.executeStatement()),
                    new AddToDailyTotalFlow(connector.executeStatementNonIdempotent())));
            try (BlobCache cache = BlobCache.open(new BlobCacheConfig(
                        Files.createTempDirectory("sqlserver-java-write-blobs").toString(), 16L << 20));
                    Worker worker = new Worker(registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
                worker.start();
            }
        }
    }

    static StepOptions writeOptions(Mutation<ExecuteStatementInput, StatementExecution> operation) {
        StepDefaults defaults = operation.definition().getStepDefaults();
        StepOptions.Builder builder = StepOptions.newBuilder().executeMethodTimeout(defaults.getExecuteMethodTimeout())
                .executeDurability(defaults.toDexStepDurability())
                .executeRetry(defaults.getExecuteRetry().toDexRetryPolicy(0));
        if (!defaults.getHeartbeatTimeout().isZero()) builder.heartbeatTimeout(defaults.getHeartbeatTimeout());
        return builder.build();
    }

    static MutationResult<StatementExecution> runWrite(Mutation<ExecuteStatementInput, StatementExecution> operation,
            Context context, ExecuteStatementInput input) {
        Call call = Call.forStep(context, new ConnectionRef("microsoft-sql-server", CONNECTION_NAME),
                operation.definition().getOperation(), 1);
        try {
            return ConnectorOperations.runMutation(operation, call, input);
        } catch (RetryException error) {
            throw ConnectorSteps.throwDexRetry(error);
        } catch (InterruptedException error) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("SQL Server statement was interrupted", error);
        }
    }
}
