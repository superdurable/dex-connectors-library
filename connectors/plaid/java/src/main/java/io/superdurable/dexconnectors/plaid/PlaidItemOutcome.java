// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import com.fasterxml.jackson.core.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;

final class PlaidItemOutcome {
    private String errorType = "", errorCode = "";
    private boolean validErrors = true;
    boolean removed;

    // A later valid value cannot repair a typed field that failed Go decoding earlier.
    static PlaidItemOutcome decode(byte[] body) {
        PlaidItemOutcome outcome = new PlaidItemOutcome();
        boolean validConfirmation = true;
        try (JsonParser parser =
                PlaidClient.JSON.createParser(new String(body, StandardCharsets.UTF_8))) {
            if (parser.nextToken() != JsonToken.START_OBJECT) return outcome;
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String name = parser.currentName();
                JsonToken token = parser.nextToken();
                if ("removed".equalsIgnoreCase(name)) {
                    if (token == JsonToken.VALUE_TRUE) outcome.removed = true;
                    else if (token == JsonToken.VALUE_FALSE || token == JsonToken.VALUE_NULL)
                        outcome.removed = false;
                    else validConfirmation = false;
                } else if ("error_type".equalsIgnoreCase(name)
                        || "error_code".equalsIgnoreCase(name)) {
                    if (token == JsonToken.VALUE_STRING) {
                        if ("error_type".equalsIgnoreCase(name))
                            outcome.errorType = parser.getText();
                        else outcome.errorCode = parser.getText();
                    } else if (token != JsonToken.VALUE_NULL) outcome.validErrors = false;
                }
                parser.skipChildren();
            }
        } catch (IOException invalid) {
            return new PlaidItemOutcome();
        }
        outcome.removed &= validConfirmation;
        return outcome;
    }

    boolean absent() {
        return validErrors && "ITEM_ERROR".equals(errorType) && "ITEM_NOT_FOUND".equals(errorCode);
    }

    boolean rejected() {
        return validErrors && !errorType.isEmpty() && !errorCode.isEmpty();
    }
}
