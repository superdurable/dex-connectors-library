// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qingcloud;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.io.UnsupportedEncodingException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.time.*;
import java.util.*;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

final class DescribeZonesQuery implements Query<DescribeZonesInput, ZonesPage> {
    private static final QueryDefinition DEFINITION =
            QingCloudClient.definition("describeZones", QueryDefinition.class);
    private static final ZonesPage EMPTY = new ZonesPage(Collections.emptyList(), 0);
    private final QingCloudClient client;

    private final Clock clock;

    DescribeZonesQuery(QingCloudClient client) {
        this(client, Clock.systemUTC());
    }

    DescribeZonesQuery(QingCloudClient client, Clock clock) {
        this.clock = Objects.requireNonNull(clock);
        this.client = Objects.requireNonNull(client);
    }

    @Override
    public QueryDefinition definition() {
        return DEFINITION;
    }

    @Override
    public QueryAttempt<ZonesPage> invoke(Call call, DescribeZonesInput input)
            throws InterruptedException {
        QingCloudClient.Credentials credentials = client.resolve(call);
        if (credentials == null
                || !QingCloudClient.validCredential(credentials.accessKeyId)
                || credentials.secretAccessKey.reveal().isEmpty())
            return failed("defect", FailureKind.AUTHENTICATION, "Invalid QingCloud credentials");
        Instant now = clock.instant();
        String timestamp = now.truncatedTo(java.time.temporal.ChronoUnit.SECONDS).toString();
        String query =
                "access_key_id="
                        + escape(credentials.accessKeyId)
                        + "&action=DescribeZones&limit=100";
        String parameters =
                "&signature_method=HmacSHA256&signature_version=1&time_stamp="
                        + escape(timestamp)
                        + "&version=1";
        String signature = signature(credentials.secretAccessKey.reveal(), query + parameters);
        String url =
                client.origin + "/iaas/?" + query + "&signature=" + escape(signature) + parameters;
        ProviderHttpRequest request =
                ProviderHttpRequest.newBuilder("GET", url)
                        .header("Accept", "application/json")
                        .build();
        try (ProviderHttpResponse response = client.send(request)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), clock.instant());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            byte[] body = response.readBoundedBody(client.byteLimit());
            if (status != 200)
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "QingCloud rejected the request");
            ZoneResponse.Envelope envelope;
            try {
                envelope = ZoneResponse.document(body, ZoneResponse.Envelope::new);
            } catch (IOException malformed) {
                return invalid();
            }
            if (envelope.code == null) return invalid();
            long code = envelope.code;
            if (code == 5000 || code == 5100 || code == 5200 || code == 5300)
                return retry(FailureKind.AVAILABILITY, delay);
            if (code != 0)
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "QingCloud rejected DescribeZones");
            if (!"DescribeZonesResponse".equals(envelope.action)
                    || envelope.totalCount == null
                    || envelope.totalCount < envelope.zones.size()
                    || envelope.zones.size() > 100) return invalid();
            List<Zone> zones = new ArrayList<>();
            for (ZoneResponse.Row row : envelope.zones) {
                if (row.zoneId.isEmpty()
                        || !("active".equals(row.status)
                                || "faulty".equals(row.status)
                                || "defunct".equals(row.status))) return invalid();
                zones.add(new Zone(row.zoneId, row.status));
            }
            return QueryAttempt.branch(
                    "listed", new ZonesPage(zones, envelope.totalCount), Receipt.empty());
        } catch (BodyTooLargeException oversized) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Response exceeded configured limit");
        } catch (IOException unavailable) {
            return retry(FailureKind.TRANSPORT, Duration.ZERO);
        }
    }

    private static String signature(String secret, String parameters) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
            return Base64.getEncoder()
                    .encodeToString(
                            mac.doFinal(
                                    ("GET\n/iaas/\n" + parameters)
                                            .getBytes(StandardCharsets.UTF_8)));
        } catch (GeneralSecurityException unavailable) {
            throw new IllegalStateException(unavailable);
        }
    }

    private static String escape(String value) {
        try {
            return URLEncoder.encode(value, "UTF-8").replace("*", "%2A").replace("%7E", "~");
        } catch (UnsupportedEncodingException impossible) {
            throw new IllegalStateException(impossible);
        }
    }

    private static QueryAttempt<ZonesPage> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
    }

    private static QueryAttempt<ZonesPage> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "qingcloud", "describeZones", "Provider temporarily unavailable"),
                delay);
    }

    private static QueryAttempt<ZonesPage> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                EMPTY,
                Receipt.empty(),
                new Failure(kind, "qingcloud", "describeZones", message));
    }
}
