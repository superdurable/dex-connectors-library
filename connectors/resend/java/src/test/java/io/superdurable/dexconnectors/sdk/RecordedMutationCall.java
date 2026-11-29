// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sdk;

/** Bind the generated provider key to the attempt being replayed. */
public final class RecordedMutationCall {
    private RecordedMutationCall() {}

    /** Return the same keyed call that the production mutation runner passes to Invoke. */
    public static Call withProviderKey(Call call, String key) {
        return call.withIdempotencyKey(key);
    }
}
