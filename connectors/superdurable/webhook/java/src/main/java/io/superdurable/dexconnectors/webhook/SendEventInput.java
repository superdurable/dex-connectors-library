// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

/** JSON value to serialize, sign and POST to the selected connection. */
public final class SendEventInput {
    /** One complete JSON value. A Java null denotes a missing field. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final JsonNode payload;

    /** Construct an event, using a Jackson NullNode for explicit JSON null. */
    public SendEventInput(JsonNode payload) {
        this.payload = payload;
    }

    /** Restore the Flow input, distinguishing an absent field from JSON null. */
    @JsonCreator(mode = JsonCreator.Mode.DELEGATING)
    public static SendEventInput fromJson(ObjectNode input) {
        return new SendEventInput(input.get("payload"));
    }
}
