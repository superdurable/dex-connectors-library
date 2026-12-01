// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import java.math.BigInteger;
import java.time.OffsetDateTime;
import java.time.temporal.ChronoUnit;

final class RecordWatermark {
    private final OffsetDateTime modifiedAt;
    private final BigInteger recordId;

    private RecordWatermark(OffsetDateTime modifiedAt, BigInteger recordId) {
        this.modifiedAt = modifiedAt.truncatedTo(ChronoUnit.SECONDS);
        this.recordId = recordId;
    }

    static RecordWatermark start(ListModifiedRecordsInput input) {
        if (input.cursor.isEmpty() == input.modifiedSince.isEmpty())
            throw new IllegalArgumentException("Supply one Zoho CRM timestamp or cursor");
        if (!input.modifiedSince.isEmpty()) {
            return new RecordWatermark(CoqlQueries.parseRecordTime(input.modifiedSince), BigInteger.ZERO);
        }
        String[] parts = input.cursor.split("/", -1);
        if (parts.length != 2 || !CoqlQueries.isRecordId(parts[1]))
            throw new IllegalArgumentException("Invalid Zoho CRM cursor");
        return new RecordWatermark(CoqlQueries.parseCursorTime(parts[0]), new BigInteger(parts[1]));
    }

    RecordWatermark advance(String time, String id) {
        if (!CoqlQueries.isRecordId(id)) throw new IllegalArgumentException("Invalid Zoho CRM record ID");
        RecordWatermark next = new RecordWatermark(CoqlQueries.parseRecordTime(time), new BigInteger(id));
        if (next.modifiedAt.isBefore(modifiedAt)
                || next.modifiedAt.isEqual(modifiedAt) && recordId.signum() != 0 && next.recordId.compareTo(recordId) <= 0)
            throw new IllegalArgumentException("Zoho CRM records are out of order");
        return next;
    }

    String where() {
        String timestamp = "'" + CoqlQueries.formatUtcSeconds(modifiedAt) + "+00:00'";
        if (recordId.signum() == 0) return CoqlQueries.MODIFIED_TIME + " >= " + timestamp;
        return "(" + CoqlQueries.MODIFIED_TIME + " > " + timestamp + " or (" + CoqlQueries.MODIFIED_TIME
                + " = " + timestamp + " and id > " + recordId + "))";
    }

    String cursor() {
        return CoqlQueries.formatUtcSeconds(modifiedAt) + "Z/" + recordId;
    }
}
