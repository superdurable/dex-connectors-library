// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import io.superdurable.dex.FlowResult;
import io.superdurable.dex.FlowStatus;
import java.nio.file.Path;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import static org.junit.jupiter.api.Assertions.*;

final class LookupRefundWorkerTest {
    @TempDir Path directory;

    @Tag("dex-dev")
    @Test void runsConfiguredRefundQueryThroughDex() throws Exception {
        PostgreSqlClient postgres = PostgreSqlTestWorker.fixture();
        FlowResult result = PostgreSqlTestWorker.run(directory, new LookupRefundFlow(postgres.queryRows()),
                new LookupRefundFlow.Lookup("dex-java-fixture"));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        RowSet output = result.getSingleOutput(RowSet.class);
        assertEquals(1, output.rows.size());
        assertEquals("17.30", output.rows.get(0).get("amount_usd").textValue());
        assertTrue(output.rows.get(0).get("refund_id").isTextual());
        assertEquals("numeric", output.columns.get(1).typeName);
    }
}
