// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.snowflake;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;

import org.junit.jupiter.api.Test;

import java.math.*;
import java.time.OffsetDateTime;
import java.util.*;

class StatementBindingsTest {
    @Test
    void typedBindingsSurviveJsonPersistence() throws Exception {
        List<Object> params =
                Arrays.asList(
                        new BigInteger("90071992547409939999"),
                        new BigDecimal("0.0012300"),
                        new byte[] {0, (byte) 255},
                        OffsetDateTime.parse("1970-01-01T01:00:00.000000007+01:00"),
                        SnowflakeClient.JSON.readTree("{\"amount\":7}"),
                        null,
                        -0.0d,
                        1.0e7f);
        SubmitStatementInput original = new SubmitStatementInput("SELECT ?,?,?,?,?,?,?,?", params);
        JsonNode bindings = StatementBindings.encode(original);
        SubmitStatementInput restored =
                SnowflakeClient.JSON.readValue(
                        SnowflakeClient.JSON.writeValueAsBytes(original),
                        SubmitStatementInput.class);
        assertEquals(bindings, StatementBindings.encode(restored));
        assertEquals("90071992547409939999", bindings.at("/1/value").textValue());
        assertEquals("0.0012300", bindings.at("/2/value").textValue());
        assertEquals("00ff", bindings.at("/3/value").textValue());
        assertEquals("7 1500", bindings.at("/4/value").textValue());
        assertEquals("{\"amount\":7}", bindings.at("/5/value").textValue());
        assertTrue(bindings.at("/6/value").isNull());
        assertEquals("-0", bindings.at("/7/value").textValue());
        assertEquals("1e+07", bindings.at("/8/value").textValue());
    }

    @Test
    void placeholdersIgnoreQuotedTextAndComments() {
        SubmitStatementInput input =
                new SubmitStatementInput(
                        "SELECT '?''?', \"??\", $$?$$, ? /*?*/ -- ?\n // ?\n",
                        Collections.singletonList("input"));
        assertEquals(1, StatementBindings.encode(input).size());
        for (String sql :
                Arrays.asList(
                        "select 'x",
                        "select /*",
                        "select $$unterminated",
                        "select \"bad",
                        "select ?"))
            assertThrows(
                    IllegalArgumentException.class,
                    () -> StatementBindings.encode(new SubmitStatementInput(sql, null)));
    }

    @Test
    void rejectsInvalidUnicodeAndNonFiniteNumbers() {
        for (Object value :
                Arrays.asList("a\u0000b", "\uD800", Double.POSITIVE_INFINITY, Double.NaN))
            assertThrows(
                    IllegalArgumentException.class,
                    () ->
                            StatementBindings.encode(
                                    new SubmitStatementInput(
                                            "select ?", Collections.singletonList(value))));
    }
}
