// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import static io.superdurable.dexconnectors.freshdesk.FreshdeskClient.*;

import io.superdurable.dexconnectors.sdk.*;

abstract class TicketMutation<I, O> implements Mutation<I, O> {
    final FreshdeskClient client;
    final String operation;
    final O empty;
    private final MutationDefinition definition;

    TicketMutation(FreshdeskClient client, String operation, O empty) {
        this.client = client;
        this.operation = operation;
        this.empty = empty;
        this.definition = mutationDefinition(operation);
    }

    @Override
    public final MutationDefinition definition() {
        return definition;
    }

    @Override
    public final String idempotencyKey(CallId id, I input) {
        return id.value();
    }

    final MutationAttempt<O> defect(String message) {
        return MutationAttempt.branch(
                "defect",
                empty,
                Receipt.empty(),
                failure(operation, FailureKind.VALIDATION, message));
    }

    final MutationAttempt<O> retry(Exchange response) {
        return MutationAttempt.retry(response.failure(operation), response.retryDelay());
    }

    static boolean validAssignment(long status, long priority, long groupId, long responderId) {
        return (status == 0 || status >= 2)
                && priority >= 0
                && priority <= 4
                && groupId >= 0
                && responderId >= 0;
    }

    static boolean validText(String value) {
        return value.codePoints().noneMatch(scalar -> scalar >= 0xd800 && scalar <= 0xdfff);
    }

    static boolean nonBlank(String value) {
        return validText(value) && value.codePoints().anyMatch(scalar -> !goSpace(scalar));
    }

    static boolean noEdgeSpace(String value) {
        return value.isEmpty()
                || (!goSpace(value.codePointAt(0))
                        && !goSpace(value.codePointBefore(value.length())));
    }

    private static boolean goSpace(int scalar) {
        return Character.isSpaceChar(scalar)
                || (scalar >= '\t' && scalar <= '\r')
                || scalar == 0x85;
    }

    static String escapeHtml(String value) {
        return value.replace("\r\n", "\n")
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace("\"", "&#34;")
                .replace("'", "&#39;")
                .replace("\n", "<br>");
    }
}
