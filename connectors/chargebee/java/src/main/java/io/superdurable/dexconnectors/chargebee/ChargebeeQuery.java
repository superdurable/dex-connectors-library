// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;
import java.util.regex.Pattern;

abstract class ChargebeeQuery<I, O> implements Query<I, O> {
    private static final Pattern ID = Pattern.compile("[A-Za-z0-9_-]{1,50}");
    private final ChargebeeClient client;
    private final String operation, success;
    private final O empty;
    private final QueryDefinition definition;

    ChargebeeQuery(ChargebeeClient client, String operation, String success, O empty) {
        this.client = client;
        this.operation = operation;
        this.success = success;
        this.empty = empty;
        definition = ChargebeeClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    abstract String path(I input);

    abstract O decode(JsonNode fields, I input) throws IOException;

    public final QueryDefinition definition() {
        return definition;
    }

    public final QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        String path;
        try {
            path = path(input);
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.VALIDATION, invalid.getMessage());
        }
        try {
            String token = client.resolveToken(call);
            try (ProviderHttpResponse response = client.send(token, path)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500) {
                    Duration delay =
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now());
                    return status == 429
                            ? retry(FailureKind.RATE_LIMIT, "provider rate limit", delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "provider temporarily unavailable",
                                    delay);
                }
                if (status == 404 && success.equals("found"))
                    return failed("notFound", FailureKind.NOT_FOUND, "resource was not found");
                if (status != 200) {
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "provider rejected the request with HTTP " + status);
                }
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "provider response exceeded configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.TRANSPORT,
                            "provider response was interrupted",
                            Duration.ZERO);
                }
                try {
                    JsonNode root =
                            ChargebeeClient.JSON.readTree(
                                    new String(body, java.nio.charset.StandardCharsets.UTF_8));
                    if (root == null || !root.isObject())
                        throw new IOException("Missing Chargebee fields");
                    O output = decode(root, input);
                    if (containsCredential(
                            ChargebeeClient.JSON.valueToTree(output),
                            token,
                            ChargebeeClient.basicPayload(token)))
                        return failed(
                                "defect",
                                FailureKind.AUTHENTICATION,
                                "provider returned the connection credential");
                    return QueryAttempt.branch(success, output, Receipt.empty());
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "provider returned unusable JSON");
                }
            }
        } catch (ChargebeeClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(FailureKind.TRANSPORT, "provider request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<O> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, empty, Receipt.empty(), new Failure(kind, "chargebee", operation, message));
    }

    private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "chargebee", operation, message), delay);
    }

    private static boolean validID(String value) {
        return value != null && ID.matcher(value).matches();
    }

    private static String pagination(long limit, String token) {
        if (limit < 0
                || limit > 100
                || token.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 1000
                || token.indexOf('\r') >= 0
                || token.indexOf('\n') >= 0)
            throw new IllegalArgumentException("Invalid Chargebee pagination");
        StringJoiner query = new StringJoiner("&", "?", "").setEmptyValue("");
        if (limit > 0) query.add("limit=" + limit);
        if (!token.isEmpty()) {
            try {
                query.add(
                        "offset="
                                + java.net.URLEncoder.encode(token, "UTF-8")
                                        .replace("*", "%2A")
                                        .replace("%7E", "~"));
            } catch (java.io.UnsupportedEncodingException impossible) {
                throw new AssertionError(impossible);
            }
        }
        return query.toString();
    }

    private interface ItemReader<T> {
        T read(JsonNode object, String requested) throws IOException;
    }

    private static <T> List<T> page(JsonNode root, String resource, ItemReader<T> reader)
            throws IOException {
        JsonNode list = field(root, "list");
        if (list == null || !list.isArray()) throw new IOException("Missing Chargebee list");
        List<T> values = new ArrayList<>();
        for (JsonNode wrapper : list) values.add(reader.read(field(wrapper, resource), ""));
        return values;
    }

    private static String identity(JsonNode object, String requested) throws IOException {
        if (object == null || !object.isObject())
            throw new IOException("Missing Chargebee resource");
        String id = text(object, "id");
        if (id.isEmpty() || (!requested.isEmpty() && !requested.equals(id)))
            throw new IOException("Invalid Chargebee identity");
        return id;
    }

    private static long integer(JsonNode object, String name) throws IOException {
        JsonNode value = field(object, name);
        if (value == null || !value.isIntegralNumber() || !value.canConvertToLong())
            throw new IOException("Invalid Chargebee integer");
        return value.longValue();
    }

    private static String currency(JsonNode object) throws IOException {
        String code = text(object, "currency_code");
        if (code.getBytes(java.nio.charset.StandardCharsets.UTF_8).length != 3)
            throw new IOException("Invalid currency");
        return code;
    }

    private static SubscriptionStatus subscription(JsonNode object, String requested)
            throws IOException {
        String id = identity(object, requested), status = text(object, "status");
        if (status.codePoints()
                .allMatch(c -> (c >= 9 && c <= 13) || c == 0x85 || Character.isSpaceChar(c)))
            throw new IOException("Missing subscription status");
        return new SubscriptionStatus(id, currency(object), status);
    }

    private static CustomerIdentity customer(JsonNode object, String requested) throws IOException {
        return new CustomerIdentity(identity(object, requested), text(object, "email"));
    }

    private static InvoiceStatus invoice(JsonNode object, String requested) throws IOException {
        String id = identity(object, requested), status = text(object, "status");
        if (status.isEmpty()) throw new IOException("Missing invoice status");
        return new InvoiceStatus(id, status, currency(object), integer(object, "total"));
    }

    private static EventSummary event(JsonNode object, String requested) throws IOException {
        String id = identity(object, requested), type = text(object, "event_type");
        long at = integer(object, "occurred_at");
        if (type.isEmpty() || at <= 0) throw new IOException("Invalid event metadata");
        return new EventSummary(id, type, at);
    }

    private static boolean containsCredential(JsonNode value, String key, String basic) {
        if (value.isTextual())
            return value.textValue().contains(key) || value.textValue().contains(basic);
        for (JsonNode child : value) if (containsCredential(child, key, basic)) return true;
        return false;
    }

    private static String text(JsonNode fields, String name) throws IOException {
        JsonNode value = field(fields, name);
        if (value == null || value.isNull()) return "";
        if (!value.isTextual()) throw new IOException("Invalid Chargebee text");
        return value.textValue();
    }

    private static JsonNode field(JsonNode fields, String name) {
        JsonNode value = null;
        Iterator<Map.Entry<String, JsonNode>> entries = fields.fields();
        while (entries.hasNext()) {
            Map.Entry<String, JsonNode> entry = entries.next();
            if (entry.getKey().equalsIgnoreCase(name)) value = entry.getValue();
        }
        return value;
    }

    static final class GetSubscription
            extends ChargebeeQuery<GetSubscriptionInput, SubscriptionStatus> {
        GetSubscription(ChargebeeClient client) {
            super(client, "getSubscription", "found", new SubscriptionStatus("", "", ""));
        }

        String path(GetSubscriptionInput input) {
            if (input == null || !validID(input.subscriptionId))
                throw new IllegalArgumentException("Invalid Chargebee request");
            return "/subscriptions" + "/" + input.subscriptionId;
        }

        SubscriptionStatus decode(JsonNode root, GetSubscriptionInput input) throws IOException {
            return subscription(field(root, "subscription"), input.subscriptionId);
        }
    }

    static final class ListSubscriptions
            extends ChargebeeQuery<ListSubscriptionsInput, SubscriptionPage> {
        ListSubscriptions(ChargebeeClient client) {
            super(
                    client,
                    "listSubscriptions",
                    "listed",
                    new SubscriptionPage(Collections.emptyList(), ""));
        }

        String path(ListSubscriptionsInput input) {
            if (input == null) throw new IllegalArgumentException("Invalid Chargebee request");
            return "/subscriptions" + pagination(input.limit, input.offset);
        }

        SubscriptionPage decode(JsonNode root, ListSubscriptionsInput input) throws IOException {
            return new SubscriptionPage(
                    page(root, "subscription", ChargebeeQuery::subscription),
                    text(root, "next_offset"));
        }
    }

    static final class GetCustomer extends ChargebeeQuery<GetCustomerInput, CustomerIdentity> {
        GetCustomer(ChargebeeClient client) {
            super(client, "getCustomer", "found", new CustomerIdentity("", ""));
        }

        String path(GetCustomerInput input) {
            if (input == null || !validID(input.customerId))
                throw new IllegalArgumentException("Invalid Chargebee request");
            return "/customers" + "/" + input.customerId;
        }

        CustomerIdentity decode(JsonNode root, GetCustomerInput input) throws IOException {
            return customer(field(root, "customer"), input.customerId);
        }
    }

    static final class ListCustomers extends ChargebeeQuery<ListCustomersInput, CustomerPage> {
        ListCustomers(ChargebeeClient client) {
            super(client, "listCustomers", "listed", new CustomerPage(Collections.emptyList(), ""));
        }

        String path(ListCustomersInput input) {
            if (input == null) throw new IllegalArgumentException("Invalid Chargebee request");
            return "/customers" + pagination(input.limit, input.offset);
        }

        CustomerPage decode(JsonNode root, ListCustomersInput input) throws IOException {
            return new CustomerPage(
                    page(root, "customer", ChargebeeQuery::customer), text(root, "next_offset"));
        }
    }

    static final class GetInvoice extends ChargebeeQuery<GetInvoiceInput, InvoiceStatus> {
        GetInvoice(ChargebeeClient client) {
            super(client, "getInvoice", "found", new InvoiceStatus("", "", "", 0));
        }

        String path(GetInvoiceInput input) {
            if (input == null || !validID(input.invoiceId))
                throw new IllegalArgumentException("Invalid Chargebee request");
            return "/invoices" + "/" + input.invoiceId;
        }

        InvoiceStatus decode(JsonNode root, GetInvoiceInput input) throws IOException {
            return invoice(field(root, "invoice"), input.invoiceId);
        }
    }

    static final class ListInvoices extends ChargebeeQuery<ListInvoicesInput, InvoicePage> {
        ListInvoices(ChargebeeClient client) {
            super(client, "listInvoices", "listed", new InvoicePage(Collections.emptyList(), ""));
        }

        String path(ListInvoicesInput input) {
            if (input == null) throw new IllegalArgumentException("Invalid Chargebee request");
            return "/invoices" + pagination(input.limit, input.offset);
        }

        InvoicePage decode(JsonNode root, ListInvoicesInput input) throws IOException {
            return new InvoicePage(
                    page(root, "invoice", ChargebeeQuery::invoice), text(root, "next_offset"));
        }
    }

    static final class GetEvent extends ChargebeeQuery<GetEventInput, EventSummary> {
        GetEvent(ChargebeeClient client) {
            super(client, "getEvent", "found", new EventSummary("", "", 0));
        }

        String path(GetEventInput input) {
            if (input == null || !validID(input.eventId))
                throw new IllegalArgumentException("Invalid Chargebee request");
            return "/events" + "/" + input.eventId;
        }

        EventSummary decode(JsonNode root, GetEventInput input) throws IOException {
            return event(field(root, "event"), input.eventId);
        }
    }

    static final class ListEvents extends ChargebeeQuery<ListEventsInput, EventPage> {
        ListEvents(ChargebeeClient client) {
            super(client, "listEvents", "listed", new EventPage(Collections.emptyList(), ""));
        }

        String path(ListEventsInput input) {
            if (input == null) throw new IllegalArgumentException("Invalid Chargebee request");
            return "/events" + pagination(input.limit, input.offset);
        }

        EventPage decode(JsonNode root, ListEventsInput input) throws IOException {
            return new EventPage(
                    page(root, "event", ChargebeeQuery::event), text(root, "next_offset"));
        }
    }
}
