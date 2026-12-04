// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

import java.math.BigDecimal;
import java.math.BigInteger;
import java.util.List;

class ExactResultRowTest {
    @Test
    void resultWireRoundTripPreservesNestedNumbers() throws Exception {
        StatementResult result =
                SnowflakeClient.JSON.readValue(
                        "{\"rows\":[{\"data\":[900719925474099312345,1.000000000000000001]},{\"count\":3}]}",
                        StatementResult.class);
        result =
                SnowflakeClient.JSON.readValue(
                        SnowflakeClient.JSON.writeValueAsBytes(result), StatementResult.class);
        List<?> data = (List<?>) result.rows.get(0).get("data");
        assertEquals(new BigInteger("900719925474099312345"), data.get(0));
        assertEquals(new BigDecimal("1.000000000000000001"), data.get(1));
        assertEquals(3, result.rows.get(1).get("count"));
    }
}
