// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rabbitmq;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.Duration;

final class GetQueueMetricsOperation implements Query<GetQueueMetricsInput, QueueMetrics> {
    private static final QueueMetrics EMPTY = new QueueMetrics("", "", 0, 0, "");
    private final RabbitMQClient client;
    private final QueryDefinition definition =
            RabbitMQClient.definition("getQueueMetrics", QueryDefinition.class);

    GetQueueMetricsOperation(RabbitMQClient client) {
        this.client = client;
        definition.validate();
    }

    public QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<QueueMetrics> invoke(Call call, GetQueueMetricsInput input)
            throws InterruptedException {
        if (input == null
                || !RabbitMQClient.identity(input.virtualHost)
                || !RabbitMQClient.identity(input.name))
            return failed("defect", FailureKind.VALIDATION, "Invalid queue identity");
        String path =
                "/api/queues/"
                        + RabbitMQClient.segment(input.virtualHost)
                        + "/"
                        + RabbitMQClient.segment(input.name);
        try (ProviderHttpResponse response = client.send(client.request(call, "GET", path, null))) {
            int status = response.getStatusCode();
            if (status == 429 || status == 408 || status >= 500)
                return retry(
                        status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                        "RabbitMQ temporarily unavailable",
                        RabbitMQClient.retryDelay(response));
            if (status != 200)
                return failed(
                        status == 404 ? "notFound" : "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "RabbitMQ rejected HTTP " + status);
            byte[] body = response.readBoundedBody(client.byteLimit());
            ManagementReply reply;
            try {
                reply = ManagementReply.read(body, ManagementReply.Kind.METRICS);
            } catch (IOException malformed) {
                return invalid();
            }
            if (!reply.host.equals(input.virtualHost) || !reply.name.equals(input.name))
                return invalid();
            if (reply.consumers == null || reply.messages == null || reply.state == null)
                return retry(
                        FailureKind.AVAILABILITY,
                        "RabbitMQ has not collected queue statistics yet",
                        Duration.ZERO);
            if (reply.messages < 0 || reply.consumers < 0 || reply.state.isEmpty())
                return invalid();
            return QueryAttempt.branch(
                    "found",
                    new QueueMetrics(
                            reply.host, reply.name, reply.messages, reply.consumers, reply.state),
                    Receipt.empty());
        } catch (RabbitMQClient.CredentialFailure invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, "RabbitMQ credentials unavailable");
        } catch (BodyTooLargeException oversized) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "RabbitMQ response exceeded configured limit");
        } catch (IOException | AddressRefusalException error) {
            return retry(FailureKind.TRANSPORT, "RabbitMQ request failed", Duration.ZERO);
        }
    }

    private static QueryAttempt<QueueMetrics> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "RabbitMQ returned invalid metrics");
    }

    private static QueryAttempt<QueueMetrics> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "rabbitmq", "getQueueMetrics", message));
    }

    private static QueryAttempt<QueueMetrics> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "rabbitmq", "getQueueMetrics", message), delay);
    }
}
