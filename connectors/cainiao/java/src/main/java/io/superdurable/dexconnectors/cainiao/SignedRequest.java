// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cainiao;

import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest;

import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.util.*;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

final class SignedRequest {
    static ProviderHttpRequest build(
            String endpoint, Credentials account, QueryWaybillTraceInput input, Instant now)
            throws IOException {
        String timestamp =
                DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss", Locale.ROOT)
                        .withZone(ZoneOffset.ofHours(8))
                        .format(now);
        Map<String, String> fields = new TreeMap<>();
        fields.put("app_key", account.appKey);
        fields.put("method", "cainiao.waybill.logisticstrace.get");
        fields.put("format", "json");
        fields.put("session", account.sessionKey.reveal());
        fields.put("sign_method", "hmac");
        fields.put("timestamp", timestamp);
        fields.put("v", "2.0");
        fields.put("cp_code", input.carrierCode);
        fields.put("waybill_code", input.waybillCode);
        StringBuilder canonical = new StringBuilder();
        fields.forEach((key, value) -> canonical.append(key).append(value));
        try {
            Mac signer = Mac.getInstance("HmacMD5");
            signer.init(
                    new SecretKeySpec(
                            account.appSecret.reveal().getBytes(StandardCharsets.UTF_8),
                            "HmacMD5"));
            fields.put(
                    "sign",
                    hex(signer.doFinal(canonical.toString().getBytes(StandardCharsets.UTF_8))));
        } catch (GeneralSecurityException unavailable) {
            throw new IllegalStateException("TOP signing unavailable", unavailable);
        }
        return ProviderHttpRequest.newBuilder("POST", endpoint)
                .header("Content-Type", "application/x-www-form-urlencoded; charset=utf-8")
                .header("Accept", "application/json")
                .body(form(fields).getBytes(StandardCharsets.UTF_8))
                .build();
    }

    private static String form(Map<String, String> fields) throws IOException {
        StringJoiner encoded = new StringJoiner("&");
        for (Map.Entry<String, String> entry : fields.entrySet())
            encoded.add(
                    URLEncoder.encode(entry.getKey(), "UTF-8")
                            + "="
                            + URLEncoder.encode(entry.getValue(), "UTF-8"));
        return encoded.toString();
    }

    private static String hex(byte[] digest) {
        StringBuilder result = new StringBuilder();
        for (byte b : digest) result.append(String.format(Locale.ROOT, "%02X", b));
        return result.toString();
    }
}
