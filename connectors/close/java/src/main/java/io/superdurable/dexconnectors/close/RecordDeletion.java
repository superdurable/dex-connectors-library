// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import java.util.function.Function;

final class RecordDeletion<I, O> extends RecordWrite<I, O> {
    private final Function<String, O> deleted;

    RecordDeletion(
            CloseClient client,
            String operation,
            String collection,
            String prefix,
            String validationMessage,
            Function<I, String> identifier,
            Function<String, O> deleted) {
        super(
                client,
                operation,
                collection,
                prefix,
                validationMessage,
                identifier,
                "DELETE",
                "deleted",
                deleted.apply(""));
        this.deleted = deleted;
    }

    @Override
    byte[] requestBody(I input) {
        return null;
    }

    @Override
    O result(String id, byte[] body) {
        return deleted.apply(id);
    }
}
