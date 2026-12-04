// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.airtable;

import static org.junit.jupiter.api.Assertions.*;

import java.time.Instant;
import org.junit.jupiter.api.Test;

class RecordChangeCursorTest {
  private static final String FIELD = "fldModified000001";

  @Test
  void restoresGoVersionTwoWirePosition() throws Exception {
    String token =
        "{\"v\":2,\"fieldId\":\"fldModified000001\",\"after\":\"2026-01-01T00:00:04Z\",\"seen\":[\"recPolicyStandard:3500\",\"recReviewCreated1:0\"],\"scan\":{\"since\":\"2025-12-31T23:59:58Z\",\"offset\":\"page-two\"}}";
    RecordChangeCursor pos = RecordChangeCursor.decode(token, FIELD);
    assertEquals(token, pos.token());
    Instant at = Instant.parse("2026-01-01T00:00:00.500Z");
    assertTrue(pos.delivered("recPolicyStandard", at));
    assertFalse(pos.delivered("recReviewCreated1", at));
    assertTrue(pos.delivered("recOtherRecord001", at.minusSeconds(5)));
    assertEquals(Instant.parse("2025-12-31T23:59:58Z"), pos.filterSince());
    assertThrows(
        RecordChangeFetcher.InvalidCursor.class,
        () -> RecordChangeCursor.decode(token, "fldOtherField0001"));
    assertThrows(
        RecordChangeFetcher.InvalidCursor.class,
        () -> RecordChangeCursor.decode(token.replace(":3500", ":-10"), FIELD));
  }

  @Test
  void advancesPastMoreThanTwoThousandTiedRecords() throws Exception {
    RecordChangeCursor pos = new RecordChangeCursor(FIELD);
    Instant at = Instant.parse("2026-02-01T00:00:00Z");
    for (int i = 0; i < 2600; i++) {
      String id = String.format(java.util.Locale.ROOT, "rec%014d", i);
      assertFalse(pos.delivered(id, at));
      pos.deliver(id, at);
    }
    pos = RecordChangeCursor.decode(pos.token(), FIELD);
    pos.closeBurst();
    assertTrue(pos.delivered("rec00000000000000", at));
    assertTrue(pos.delivered("rec00000000002599", at));
    assertFalse(pos.delivered("rec00000000000000", at.plusMillis(1)));
  }
}
