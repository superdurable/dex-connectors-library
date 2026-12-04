// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.MutationDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;

final class JiraTransitionIssue implements Mutation<TransitionIssueInput, TransitionIssueOutput> {
    private static final String OPERATION = "transitionIssue";
    private static final TransitionIssueOutput EMPTY = new TransitionIssueOutput("", "", null, null, null, false, null, null);
    private final JiraClient client;
    private final MutationDefinition definition = JiraClient.mutationDefinition(OPERATION);

    JiraTransitionIssue(JiraClient client) {
        this.client = client;
    }

    @Override public MutationDefinition definition() {
        return definition;
    }

    @Override public String idempotencyKey(CallId callId, TransitionIssueInput input) {
        return callId.value();
    }

    @Override public MutationAttempt<TransitionIssueOutput> invoke(Call call, TransitionIssueInput input)
            throws InterruptedException {
        Selection selection;
        try {
            selection = new Selection(input);
        } catch (IllegalArgumentException invalid) {
            return refusal("defect", EMPTY, FailureKind.VALIDATION, invalid.getMessage(), Receipt.empty());
        }
        if (call.getContext() == null) {
            return refusal("defect", EMPTY, FailureKind.LOCAL_DEFECT, "Jira transition requires a Dex Execute context", Receipt.empty());
        }
        JiraTransitionHistory history;
        try {
            history = JiraTransitionHistory.read(call);
        } catch (RuntimeException unavailable) {
            return retry(FailureKind.AVAILABILITY, "Jira transition checkpoint is unreadable");
        }

        JiraClient.Session session;
        try {
            session = client.openSession(call);
        } catch (JiraClient.ReadFailure unavailable) {
            if (unavailable.isRetry() || !history.canSelect) {
                history.recordNotSent(call);
                return retry(unavailable.kind, unavailable.getMessage(), unavailable.delay);
            }
            return refusal("defect", EMPTY, unavailable.kind, unavailable.getMessage(), Receipt.empty());
        }

        String path = selection.issuePath();
        JiraClient.Exchange exchange = readIssue(session, path);
        Snapshot snapshot;
        try {
            snapshot = snapshot(exchange);
        } catch (JiraClient.ReadFailure failure) {
            if (failure.isRetry()) {
                history.recordNotSent(call);
                return retry(failure.kind, failure.getMessage(), failure.delay);
            }
            return refusal(failure.branch, EMPTY, failure.kind, failure.getMessage(),
                    session.receipt(exchange, selection.issueIdOrKey));
        }

        Receipt receipt = session.receipt(exchange, snapshot.key);
        if (history.plan != null) return resume(session, selection, snapshot, history.plan, receipt);
        if (!selection.destinationName.isEmpty() && equalFold(snapshot.status.name, selection.destinationName)) {
            return transitioned(snapshot.result(snapshot.status, null, true, null, null), receipt);
        }
        List<TransitionReference> matches = selection.matches(snapshot.transitions);
        if (matches.size() == 1 && matches.get(0).destinationStatus.id.equals(snapshot.status.id)) {
            return transitioned(snapshot.result(snapshot.status, matches.get(0), true, null, null), receipt);
        }
        if (!history.canSelect) {
            return retry(FailureKind.AVAILABILITY, "An earlier Jira attempt may have transitioned the issue without a checkpoint");
        }
        if (matches.size() != 1) {
            return unavailable(snapshot, matches.isEmpty() ? FailureKind.CONFLICT : FailureKind.VALIDATION,
                    matches.isEmpty() ? "No available Jira transition matches the request"
                            : "Multiple Jira transitions match the request; set transitionId", receipt);
        }
        TransitionReference chosen = matches.get(0);
        try {
            history.recordPlan(call, snapshot.status, chosen);
        } catch (RuntimeException missed) {
            history.recordNotSent(call);
            return retry(FailureKind.AVAILABILITY, "Jira transition checkpoint could not be recorded");
        }
        return send(session, selection, snapshot, chosen);
    }

    private MutationAttempt<TransitionIssueOutput> resume(JiraClient.Session session, Selection selection,
            Snapshot snapshot, JiraTransitionHistory.Plan plan, Receipt receipt) throws InterruptedException {
        if (snapshot.status.id.equals(plan.destinationStatusId)) {
            TransitionReference completed = new TransitionReference(plan.transitionId, plan.transitionName, snapshot.status);
            return transitioned(snapshot.result(snapshot.status, completed, true, null, null), receipt);
        }
        if (!snapshot.status.id.equals(plan.sourceStatusId)) {
            return unavailable(snapshot, FailureKind.CONFLICT,
                    "The Jira issue moved to a status outside the recorded transition", receipt);
        }
        for (TransitionReference transition : snapshot.transitions) {
            if (transition.id.equals(plan.transitionId) && transition.destinationStatus.id.equals(plan.destinationStatusId)) {
                return send(session, selection, snapshot, transition);
            }
        }
        return unavailable(snapshot, FailureKind.CONFLICT, "The recorded Jira transition is no longer available", receipt);
    }

    private MutationAttempt<TransitionIssueOutput> send(JiraClient.Session session, Selection selection,
            Snapshot snapshot, TransitionReference chosen) throws InterruptedException {
        ObjectNode body = JiraClient.JSON.createObjectNode();
        body.putObject("transition").put("id", chosen.id);
        if (!selection.resolutionName.isEmpty()) {
            body.putObject("fields").putObject("resolution").put("name", selection.resolutionName);
        }
        // A 401 proves Jira did not apply the transition, so the session can refresh and repeat this request.
        JiraClient.Exchange response = session.read("POST", selection.issuePath() + "/transitions",
                body.toString().getBytes(StandardCharsets.UTF_8));
        Receipt receipt = session.receipt(response, snapshot.key);
        int status = response.status;
        if (status >= 200 && status < 300) {
            return transitioned(snapshot.result(chosen.destinationStatus, chosen, false, null, null), receipt);
        }
        if (status == 404 && response.bodyFailure == null) {
            return refusal("notFound", snapshot.result(snapshot.status, chosen, false, null, null),
                    FailureKind.NOT_FOUND, "Jira issue was not found or is not visible", receipt);
        }
        if (status == 429 || status == 503) {
            return retry(JiraClient.statusKind(status), "Jira transition is temporarily unavailable", response.retryAfter);
        }
        if (status == 0 && response.isProvablyNotSent) {
            return retry(FailureKind.TRANSPORT, "Jira could not be reached");
        }
        if (response.bodyFailure == null && JiraIssueWire.isDefiniteWriteRefusal(status)) {
            return classifyRefusal(session, selection, snapshot, chosen, response, receipt);
        }
        if (status > 0 && status < 400) {
            return retry(FailureKind.PROTOCOL, "Jira returned unexpected HTTP " + status + " for the transition");
        }
        if (status == 409) {
            return retry(FailureKind.CONFLICT, "Jira reported a conflicting update", response.retryAfter);
        }
        return retry(FailureKind.AVAILABILITY, "Jira did not confirm the transition", response.retryAfter);
    }

    private MutationAttempt<TransitionIssueOutput> classifyRefusal(JiraClient.Session session, Selection selection,
            Snapshot previous, TransitionReference chosen, JiraClient.Exchange response, Receipt receipt)
            throws InterruptedException {
        Snapshot reread;
        try {
            reread = snapshot(readIssue(session, selection.issuePath()));
        } catch (JiraClient.ReadFailure unavailable) {
            return retry(FailureKind.AVAILABILITY, "Jira refused the transition and the issue could not be read back");
        }
        if (reread.status.id.equals(chosen.destinationStatus.id)) {
            return transitioned(previous.result(reread.status, chosen, false, null, null), receipt);
        }
        List<String> fields = JiraIssueWire.rejectedFields(response.document);
        String message = "Jira rejected the transition with HTTP " + response.status;
        if (!fields.isEmpty()) message += " (fields: " + String.join(", ", fields) + ")";
        return refusal("providerRejected", previous.result(reread.status, chosen, false, null, fields),
                JiraClient.statusKind(response.status), message, receipt);
    }

    private static JiraClient.Exchange readIssue(JiraClient.Session session, String path) throws InterruptedException {
        return session.read("GET", path + "?expand=transitions&fields=status", null);
    }

    private static Snapshot snapshot(JiraClient.Exchange exchange) throws JiraClient.ReadFailure {
        int status = exchange.status;
        if (status >= 400 && status < 500 && status != 408 && status != 429) {
            if (exchange.bodyFailure != null || !JiraIssueWire.isDefiniteWriteRefusal(status)) {
                throw JiraClient.ReadFailure.retry(FailureKind.AVAILABILITY,
                        "Jira issue response cannot confirm its status", exchange.retryAfter);
            }
            if (status == 404) throw new JiraClient.ReadFailure("notFound", FailureKind.NOT_FOUND,
                    "Jira issue was not found or is not visible", Duration.ZERO);
        }
        JsonNode resource;
        try {
            resource = exchange.readDocument();
        } catch (JiraClient.ReadFailure unreadable) {
            if (!"invalidResponse".equals(unreadable.branch)) throw unreadable;
            throw JiraClient.ReadFailure.retry(unreadable.kind, unreadable.getMessage(), unreadable.delay);
        }
        try {
            return Snapshot.decode(resource);
        } catch (IllegalArgumentException invalid) {
            throw JiraClient.ReadFailure.retry(FailureKind.PROTOCOL, "Jira returned an invalid issue or transition list", Duration.ZERO);
        }
    }

    private static MutationAttempt<TransitionIssueOutput> transitioned(TransitionIssueOutput output, Receipt receipt) {
        return MutationAttempt.branch("transitioned", output, receipt);
    }

    private static MutationAttempt<TransitionIssueOutput> unavailable(Snapshot snapshot, FailureKind kind,
            String message, Receipt receipt) {
        return refusal("transitionUnavailable", snapshot.result(snapshot.status, null, false, snapshot.transitions, null),
                kind, message, receipt);
    }

    private static MutationAttempt<TransitionIssueOutput> refusal(String branch, TransitionIssueOutput output,
            FailureKind kind, String message, Receipt receipt) {
        return MutationAttempt.branch(branch, output, receipt, new Failure(kind, "jira", OPERATION, message));
    }

    private static MutationAttempt<TransitionIssueOutput> retry(FailureKind kind, String message) {
        return retry(kind, message, Duration.ZERO);
    }

    private static MutationAttempt<TransitionIssueOutput> retry(FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(new Failure(kind, "jira", OPERATION, message), delay);
    }

    private static boolean equalFold(String first, String second) {
        int left = 0;
        int right = 0;
        while (left < first.length() && right < second.length()) {
            int a = first.codePointAt(left);
            int b = second.codePointAt(right);
            if (simpleFold(a) != simpleFold(b)) return false;
            left += Character.charCount(a);
            right += Character.charCount(b);
        }
        return left == first.length() && right == second.length();
    }

    private static int simpleFold(int value) {
        // Jira's Go contract uses Unicode simple folding without Turkic I substitutions.
        if (value == 0x130 || value == 0x131) return value;
        return Character.toLowerCase(Character.toUpperCase(value));
    }

    private static final class Selection {
        final String issueIdOrKey;
        final String transitionId;
        final String transitionName;
        final String destinationName;
        final String resolutionName;

        Selection(TransitionIssueInput input) {
            if (input == null) throw new IllegalArgumentException("Jira transition input is required");
            issueIdOrKey = JiraIssueWire.trim(input.issueIdOrKey);
            if (!JiraIssueWire.NUMERIC_ID.matcher(issueIdOrKey).matches() && !JiraIssueWire.ISSUE_KEY.matcher(issueIdOrKey).matches())
                throw new IllegalArgumentException("issueIdOrKey must be an issue key or numeric ID");
            transitionId = JiraIssueWire.trim(input.transitionId);
            if (!transitionId.isEmpty() && !JiraIssueWire.NUMERIC_ID.matcher(transitionId).matches())
                throw new IllegalArgumentException("transitionId must be a numeric transition ID");
            transitionName = validatedName(input.transitionName, "transitionName");
            destinationName = validatedName(input.destinationStatusName, "destinationStatusName");
            resolutionName = validatedName(input.resolutionName, "resolutionName");
            if (transitionId.isEmpty() && transitionName.isEmpty() && destinationName.isEmpty())
                throw new IllegalArgumentException("set transitionId, transitionName, or destinationStatusName");
        }

        String issuePath() {
            return "/issue/" + issueIdOrKey;
        }

        List<TransitionReference> matches(List<TransitionReference> transitions) {
            List<TransitionReference> matching = new ArrayList<>();
            for (TransitionReference candidate : transitions) {
                if ((transitionId.isEmpty() || transitionId.equals(candidate.id))
                        && (transitionName.isEmpty() || equalFold(transitionName, JiraIssueWire.trim(candidate.name)))
                        && (destinationName.isEmpty() || equalFold(destinationName, candidate.destinationStatus.name))) {
                    matching.add(candidate);
                }
            }
            return matching;
        }

        private static String validatedName(String name, String field) {
            String trimmed = JiraIssueWire.trim(name);
            if (!StandardCharsets.UTF_8.newEncoder().canEncode(trimmed) || trimmed.codePointCount(0, trimmed.length()) > 255
                    || trimmed.chars().anyMatch(character -> character < ' ' || character == 127)) {
                throw new IllegalArgumentException(field + " must be a single line of up to 255 characters without controls");
            }
            return trimmed;
        }
    }

    private static final class Snapshot {
        final String id;
        final String key;
        final Issue.Status status;
        final List<TransitionReference> transitions;

        Snapshot(String id, String key, Issue.Status status, List<TransitionReference> transitions) {
            this.id = id;
            this.key = key;
            this.status = status;
            this.transitions = transitions;
        }

        static Snapshot decode(JsonNode resource) {
            JsonNode issue = JiraIssueWire.object(resource);
            String id = JiraIssueWire.text(issue.path("id"));
            String key = JiraIssueWire.text(issue.path("key"));
            JsonNode rawStatus = JiraIssueWire.object(issue.path("fields")).path("status");
            if (!JiraIssueWire.NUMERIC_ID.matcher(id).matches() || !JiraIssueWire.ISSUE_KEY.matcher(key).matches()
                    || JiraIssueWire.absent(rawStatus)) {
                throw new IllegalArgumentException("Jira issue status or identity is invalid");
            }
            Issue.Status status = JiraIssueWire.readStatus(rawStatus);
            List<TransitionReference> transitions = new ArrayList<>();
            for (JsonNode value : JiraIssueWire.array(issue.path("transitions"))) {
                JsonNode raw = JiraIssueWire.object(value);
                String transitionId = JiraIssueWire.text(raw.path("id"));
                String name = JiraIssueWire.text(raw.path("name"));
                JsonNode destination = raw.path("to");
                Issue.Status resolved = JiraIssueWire.absent(destination) ? null : JiraIssueWire.readStatus(destination);
                if (!transitionId.isEmpty() && resolved != null && transitions.size() < 50) {
                    transitions.add(new TransitionReference(transitionId, name, resolved));
                }
            }
            return new Snapshot(id, key, status, transitions);
        }

        TransitionIssueOutput result(Issue.Status state, TransitionReference transition, boolean wasAlreadyThere,
                List<TransitionReference> available, List<String> rejected) {
            return new TransitionIssueOutput(id, key, status, state, transition, wasAlreadyThere, available, rejected);
        }
    }
}
