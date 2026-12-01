// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mysql;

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
        String orderId = "java-mysql-" + java.util.UUID.randomUUID();
        try (java.sql.Connection database = QueryRowsTest.directConnection();
                java.sql.Statement schema = database.createStatement()) {
            String fixtureSchema = new String(java.nio.file.Files.readAllBytes(
                    java.nio.file.Paths.get("../go/examples/record-refund/schema.sql")),
                    java.nio.charset.StandardCharsets.UTF_8);
            for (String statement : fixtureSchema.replaceAll("(?m)^--.*$", "").split(";")) {
                if (!statement.trim().isEmpty()) schema.execute(statement);
            }
            try (java.sql.PreparedStatement seed = database.prepareStatement(
                    "INSERT INTO refund_ledger (order_id, amount_usd, idempotency_key) VALUES (?,17.30,?)")) {
                seed.setString(1, orderId);
                seed.setString(2, java.util.UUID.randomUUID().toString());
                seed.executeUpdate();
            }
        }
        MySqlClient mysql = MySqlTestWorker.fixture();
        FlowResult result = MySqlTestWorker.run(directory, new LookupRefundFlow(mysql.queryRows()),
                new LookupRefundFlow.Lookup(orderId));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        RowSet output = result.getSingleOutput(RowSet.class);
        assertEquals(1, output.rows.size());
        assertEquals("17.30", output.rows.get(0).get("amount_usd").textValue());
        assertTrue(output.rows.get(0).get("refund_id").isTextual());
        assertEquals("DECIMAL", output.columns.get(1).typeName);
    }
}
