// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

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
import org.postgresql.core.NativeQuery;

final class ExecuteStatementOperation implements Mutation<ExecuteStatementInput, StatementExecution> {
    static final String EXECUTE = "execute";
    static final String NON_IDEMPOTENT = "executeNonIdempotent";
    private final PostgreSqlClient client;
    private final String operation;
    private final MutationDefinition definition;

    ExecuteStatementOperation(PostgreSqlClient client, String operation) {
        this.client = client;
        this.operation = operation;
        this.definition = PostgreSqlClient.definition(operation, MutationDefinition.class);
    }

    @Override public MutationDefinition definition() { return definition; }

    @Override public String idempotencyKey(CallId callId, ExecuteStatementInput input) { return callId.value(); }

    @Override public MutationAttempt<StatementExecution> invoke(Call call, ExecuteStatementInput input)
            throws InterruptedException {
        BoundStatement statement;
        NativeQuery query;
        try {
            statement = bind(call, input);
            query = statement.nativeQuery(true);
        } catch (IllegalArgumentException invalid) {
            return failed(call, null, defect(invalid.getMessage()));
        }
        if (EXECUTE.equals(operation)) {
            return run(call, input, query, statement, null, false);
        }
        Fence fence;
        try {
            fence = new Fence(call, definition.getStepDefaults().getExecuteMethodTimeout(), 5.0 / 6.0, call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return failed(call, null, new PostgreSqlFailure("defect", FailureKind.LOCAL_DEFECT,
                    "PostgreSQL dispatch fence could not start"));
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED) {
            return checkpointRetry("The PostgreSQL dispatch checkpoint could not be read");
        }
        if (decision.getKind() != DecisionKind.SEND_ALLOWED) return uncertain(call, null, earlierCommit());
        return run(call, input, query, statement, fence, decision.getMaximumPriorSends() > 0);
    }

    private MutationAttempt<StatementExecution> run(Call call, ExecuteStatementInput input,
            NativeQuery query, BoundStatement statement, Fence fence, boolean hasPriorSend) throws InterruptedException {
        try (PostgreSqlSession session = client.open(call)) {
            StatementExecution output;
            try {
                output = session.write(query, statement.values, input.maxRowsAffected);
            } catch (SQLException error) {
                return beforeCommit(call, session, fence, hasPriorSend, PostgreSqlFailure.fromSql(error, false));
            } catch (IllegalArgumentException invalid) {
                return beforeCommit(call, session, fence, hasPriorSend, defect(invalid.getMessage()));
            } catch (PostgreSqlFailure failure) {
                return beforeCommit(call, session, fence, hasPriorSend, failure);
            }
            return commit(call, session, fence, hasPriorSend, output);
        } catch (PostgreSqlFailure failure) {
            return beforeCommit(call, null, fence, hasPriorSend, failure);
        }
    }

    private MutationAttempt<StatementExecution> commit(Call call, PostgreSqlSession session,
            Fence fence, boolean hasPriorSend, StatementExecution output) throws InterruptedException {
        PostgreSqlSession.CommitResult result;
        try {
            result = fence == null ? session.commit(null) : fence.dispatch(session::commit);
        } catch (CheckpointException | InsufficientAttemptTimeException | DispatchNotAllowedException notSent) {
            return checkpointRetry("PostgreSQL rolled back before the dispatch checkpoint allowed COMMIT");
        } catch (IOException lost) {
            return uncertain(call, session, PostgreSqlFailure.commitUnknown(""));
        }
        if (result.failure == null) {
            return MutationAttempt.branch("completed", output, QueryRowsOperation.receipt(call, session, ""));
        }
        if (fence == null) return failed(call, session, result.failure);
        if (result.unknown) return uncertain(call, session, result.failure);
        try {
            fence.recordCanResend();
        } catch (RuntimeException unavailable) {
            // If checkpointing fails, a later attempt may report uncertainty.
        }
        if (hasPriorSend && result.failure.branch != null) return uncertain(call, session, earlierCommit());
        return failed(call, session, result.failure);
    }

    private MutationAttempt<StatementExecution> beforeCommit(Call call, PostgreSqlSession session,
            Fence fence, boolean hasPriorSend, PostgreSqlFailure failure) {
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

    private MutationAttempt<StatementExecution> failed(Call call, PostgreSqlSession session, PostgreSqlFailure error) {
        if (error.branch == null) return MutationAttempt.retry(error.sdkFailure(operation));
        return MutationAttempt.branch(error.branch, StatementExecution.empty(),
                QueryRowsOperation.receipt(call, session, error.sqlState), error.sdkFailure(operation));
    }

    private MutationAttempt<StatementExecution> uncertain(Call call, PostgreSqlSession session, PostgreSqlFailure error) {
        return MutationAttempt.uncertain(StatementExecution.empty(), error.sdkFailure(operation),
                QueryRowsOperation.receipt(call, session, error.sqlState));
    }

    private MutationAttempt<StatementExecution> checkpointRetry(String message) {
        return MutationAttempt.retry(new PostgreSqlFailure(null, FailureKind.AVAILABILITY, message).sdkFailure(operation));
    }

    private static BoundStatement bind(Call call, ExecuteStatementInput input) {
        if (input == null) throw new IllegalArgumentException("PostgreSQL write input is required");
        if (input.maxRowsAffected != null && input.maxRowsAffected < 0) {
            throw new IllegalArgumentException("maxRowsAffected cannot be negative");
        }
        if (input.idempotencyKeyPlaceholder == 0) return new BoundStatement(input.statement, input.parameters);
        int lastPlaceholder = input.parameters.size() + 1;
        if (input.idempotencyKeyPlaceholder != lastPlaceholder) {
            throw new IllegalArgumentException("idempotencyKeyPlaceholder must be zero or " + lastPlaceholder);
        }
        List<JsonNode> parameters = new ArrayList<>(input.parameters);
        parameters.add(TextNode.valueOf(call.getIdempotencyKey()));
        return new BoundStatement(input.statement, parameters);
    }

    private static PostgreSqlFailure defect(String message) {
        return new PostgreSqlFailure("defect", FailureKind.VALIDATION, message);
    }

    private static PostgreSqlFailure earlierCommit() {
        return new PostgreSqlFailure(null, FailureKind.TRANSPORT, "An earlier PostgreSQL attempt may have committed");
    }
}
