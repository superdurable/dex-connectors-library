// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.util.Collections;

class TicketChangeCursorTest {
    @Test
    void usesFloorForBacklogButPreservesSameSecondOffset() throws Exception {
        String token =
                "{\"updatedSince\":\"2026-01-01T12:00:20Z\",\"floor\":\"2026-01-01T12:00:15Z\","
                        + "\"windowStart\":\"2026-01-01T12:00:10Z\",\"page\":2}";
        TicketChangeCursor.Position position = TicketChangeCursor.decode(token);
        assertEquals(Instant.parse("2026-01-01T12:00:10Z"), position.window);
        assertEquals(2, position.page);
        TicketChangeCursor.Position backlog =
                TicketChangeCursor.decode(token.replace(",\"page\":2", ""));
        assertEquals(Instant.parse("2026-01-01T12:00:15Z"), backlog.window);
        assertEquals(1, backlog.page);
        assertThrows(
                TicketChangeFetcher.InvalidCursor.class,
                () -> TicketChangeCursor.decode(token.replace("\"page\":2", "\"page\":301")));
    }

    @Test
    void dropsAnEntireSecondIfItsDeduplicationKeysOverflow() {
        TicketChangeCursor cursor = new TicketChangeCursor();
        for (int index = 1; index <= 1500; index++) cursor.delivered.add(index + "@100");
        cursor.delivered.add("2000@101");
        cursor.finish(Instant.ofEpochSecond(101), Instant.ofEpochSecond(100), null);
        assertEquals(Collections.singletonList("2000@101"), cursor.delivered);
        assertEquals(Instant.ofEpochSecond(101).toString(), cursor.floor);
    }
}
