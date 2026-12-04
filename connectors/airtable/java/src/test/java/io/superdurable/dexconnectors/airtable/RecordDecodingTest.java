// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import static org.junit.jupiter.api.Assertions.*;

import java.nio.charset.StandardCharsets;
import org.junit.jupiter.api.Test;

class RecordDecodingTest {
  @Test
  void preservesTableNamesAndNanosecondRecords() throws Exception {
    assertEquals("Case%20%2F%20%E4%BA%BA+%3F", RecordExchange.escapeSegment("Case / 人+?"));
    byte[] wire =
        ("{\"ID\":\"recPolicyStandard\",\"createdTIME\":\"2026-11-01T12:15:12.123456789+05:30\","
                + "\"fields\":{\"Amount\":1.0000000000000000001}}")
            .getBytes(StandardCharsets.UTF_8);
    Record record = GetRecordQuery.decodeRecord(wire, "recPolicyStandard");
    assertEquals("2026-11-01T06:45:12.123456789Z", record.createdTime.toString());
    assertEquals(
        "1.0000000000000000001", record.fields.get("Amount").decimalValue().toPlainString());
    assertThrows(
        IllegalArgumentException.class,
        () -> GetRecordQuery.decodeRecord(wire, "recOtherRecord123"));
  }
}
