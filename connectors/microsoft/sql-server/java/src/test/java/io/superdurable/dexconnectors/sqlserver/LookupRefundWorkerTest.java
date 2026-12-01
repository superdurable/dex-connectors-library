// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.superdurable.dex.FlowResult;
import io.superdurable.dex.FlowStatus;
import java.nio.file.Path;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

final class LookupRefundWorkerTest {
    @TempDir Path directory;

    @Tag("dex-dev")
    @Tag("tds-dex-dev")
    @Test void runsThePreparedRefundQueryThroughDexAndTds() throws Exception {
        SqlServerClient client = SqlServerTestWorker.fixture();
        FlowResult result = SqlServerTestWorker.run(directory, new LookupRefundFlow(client.queryRows()),
                new LookupRefundFlow.Lookup("sql-server-java-fixture"));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        RowSet output = result.getSingleOutput(RowSet.class);
        assertEquals(1, output.rows.size());
        assertEquals("9007199254740993", output.rows.get(0).get("refund_id").textValue());
        assertEquals("17.30", output.rows.get(0).get("amount_usd").textValue());
    }
}
