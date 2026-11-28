// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amap;

import com.fasterxml.jackson.core.JsonGenerator;
import com.fasterxml.jackson.databind.JsonSerializer;
import com.fasterxml.jackson.databind.SerializerProvider;

import java.io.IOException;

// Go emits whole degree coordinates as JSON integers.
final class CoordinateSerializer extends JsonSerializer<Double> {
    @Override
    public void serialize(Double value, JsonGenerator output, SerializerProvider provider)
            throws IOException {
        if (value == Math.rint(value) && Math.abs(value) <= 180)
            output.writeNumber(value.intValue());
        else output.writeNumber(value);
    }
}
