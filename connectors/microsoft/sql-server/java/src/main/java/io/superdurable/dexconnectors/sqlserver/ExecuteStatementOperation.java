// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.TextNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.MutationDefinition;
import io.superdurable.dexconnectors.sdk.singledispatch.CheckpointException;
import io.superdurable.dexconnectors.sdk.singledispatch.DecisionKind;
import io.superdurable.dexconnectors.sdk.singledispatch.DispatchDecision;
import io.superdurable.dexconnectors.sdk.singledispatch.DispatchNotAllowedException;
import io.superdurable.dexconnectors.sdk.singledispatch.Fence;
import io.superdurable.dexconnectors.sdk.singledispatch.InsufficientAttemptTimeException;
import java.io.IOException;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

final class ExecuteStatementOperation implements Mutation<ExecuteStatementInput, StatementExecution> {
    static final String EXECUTE = "execute";
    static final String NON_IDEMPOTENT = "executeNonIdempotent";
    private final SqlServerClient client;
    private final String operation;
    private final MutationDefinition definition;

    ExecuteStatementOperation(SqlServerClient client, String operation) {
        this.client = client;
        this.operation = operation;
        this.definition = SqlServerClient.definition(operation, MutationDefinition.class);
    }

    @Override public MutationDefinition definition() { return definition; }

    @Override public String idempotencyKey(CallId callId, ExecuteStatementInput input) { return callId.value(); }

    @Override public MutationAttempt<StatementExecution> invoke(Call call, ExecuteStatementInput input)
            throws InterruptedException {
        BoundStatement statement;
        try {
            statement = bind(call, input);
        } catch (IllegalArgumentException invalid) {
            return failed(call, null, defect(invalid.getMessage()));
        }
        if (EXECUTE.equals(operation)) {
            return run(call, input, statement, null, false);
        }
        Fence fence;
        try {
            fence = new Fence(call, definition.getStepDefaults().getExecuteMethodTimeout(), 5.0 / 6.0, call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return failed(call, null, new SqlServerFailure("defect", FailureKind.LOCAL_DEFECT,
                    "SQL Server dispatch fence could not start"));
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED) {
            return checkpointRetry("The SQL Server dispatch checkpoint could not be read");
        }
        if (decision.getKind() != DecisionKind.SEND_ALLOWED) return uncertain(call, null, earlierCommit());
        return run(call, input, statement, fence, decision.getMaximumPriorSends() > 0);
    }

    private MutationAttempt<StatementExecution> run(Call call, ExecuteStatementInput input,
            BoundStatement statement, Fence fence, boolean hasPriorSend) throws InterruptedException {
        try (SqlServerSession session = client.open(call)) {
            StatementExecution output;
            try {
                output = session.write(statement, input);
            } catch (SQLException error) {
                return beforeCommit(call, session, fence, hasPriorSend, SqlServerFailure.fromSql(error, false));
            } catch (IllegalArgumentException invalid) {
                return beforeCommit(call, session, fence, hasPriorSend, defect(invalid.getMessage()));
            } catch (SqlServerFailure failure) {
                return beforeCommit(call, session, fence, hasPriorSend, failure);
            }
            return commit(call, session, fence, hasPriorSend, output);
        } catch (SqlServerFailure failure) {
            return beforeCommit(call, null, fence, hasPriorSend, failure);
        }
    }

    private MutationAttempt<StatementExecution> commit(Call call, SqlServerSession session,
            Fence fence, boolean hasPriorSend, StatementExecution output) throws InterruptedException {
        SqlServerFailure failure;
        try {
            failure = fence == null ? session.commit(null) : fence.dispatch(session::commit);
        } catch (CheckpointException | InsufficientAttemptTimeException | DispatchNotAllowedException notSent) {
            return checkpointRetry("SQL Server rolled back before the dispatch checkpoint allowed COMMIT");
        } catch (IOException lost) {
            return uncertain(call, session, SqlServerFailure.commitUnknown());
        }
        if (failure == null) {
            return MutationAttempt.branch("completed", output, QueryRowsOperation.receipt(call, session, null));
        }
        if ("uncertain".equals(failure.branch)) {
            if (fence != null) return uncertain(call, session, failure);
            return MutationAttempt.retry(failure.sdkFailure(operation));
        }
        if (fence == null) return failed(call, session, failure);
        try {
            fence.recordCanResend();
        } catch (RuntimeException unavailable) {
            // If checkpointing fails, a later attempt may report uncertainty.
        }
        if (hasPriorSend && failure.branch != null) return uncertain(call, session, earlierCommit());
        return failed(call, session, failure);
    }

    private MutationAttempt<StatementExecution> beforeCommit(Call call, SqlServerSession session,
            Fence fence, boolean hasPriorSend, SqlServerFailure failure) {
        if (fence != null) {
            if (hasPriorSend && failure.branch != null) return uncertain(call, session, earlierCommit());
            if (!hasPriorSend) {
                try {
                    fence.recordNotSent();
                } catch (RuntimeException unavailable) {
                    // A failed checkpoint cannot authorize a write.
                }
            }
        }
        return failed(call, session, failure);
    }

    private MutationAttempt<StatementExecution> failed(Call call, SqlServerSession session, SqlServerFailure error) {
        if (error.branch == null) return MutationAttempt.retry(error.sdkFailure(operation));
        return MutationAttempt.branch(error.branch, StatementExecution.empty(),
                QueryRowsOperation.receipt(call, session, error), error.sdkFailure(operation));
    }

    private MutationAttempt<StatementExecution> uncertain(Call call, SqlServerSession session, SqlServerFailure error) {
        return MutationAttempt.uncertain(StatementExecution.empty(), error.sdkFailure(operation),
                QueryRowsOperation.receipt(call, session, error));
    }

    private MutationAttempt<StatementExecution> checkpointRetry(String message) {
        return MutationAttempt.retry(new SqlServerFailure(null, FailureKind.AVAILABILITY, message).sdkFailure(operation));
    }

    private static BoundStatement bind(Call call, ExecuteStatementInput input) {
        if (input == null) throw new IllegalArgumentException("SQL Server write input is required");
        if (input.maxRowsAffected != null && input.maxRowsAffected < 0) {
            throw new IllegalArgumentException("maxRowsAffected cannot be negative");
        }
        if (input.idempotencyKeyPlaceholder == 0) return new BoundStatement(input.statement, input.parameters, true);
        int lastPlaceholder = input.parameters.size() + 1;
        if (input.idempotencyKeyPlaceholder != lastPlaceholder) {
            throw new IllegalArgumentException("idempotencyKeyPlaceholder must be zero or " + lastPlaceholder);
        }
        List<JsonNode> parameters = new ArrayList<>(input.parameters);
        parameters.add(TextNode.valueOf(call.getIdempotencyKey()));
        return new BoundStatement(input.statement, parameters, true);
    }

    private static SqlServerFailure defect(String message) {
        return new SqlServerFailure("defect", FailureKind.VALIDATION, message);
    }

    private static SqlServerFailure earlierCommit() {
        return new SqlServerFailure(null, FailureKind.TRANSPORT, "An earlier SQL Server attempt may have committed");
    }
}
