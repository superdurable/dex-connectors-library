// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.threatbook;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.util.*;

final class CheckIPReputationQuery
    implements Query<CheckIPReputationInput, CheckIPReputationOutput> {
  private final ThreatBookClient client;
  private final QueryDefinition definition =
      ThreatBookClient.definition("checkIPReputation", QueryDefinition.class);

  CheckIPReputationQuery(ThreatBookClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public QueryDefinition definition() {
    return definition;
  }

  @Override
  public QueryAttempt<CheckIPReputationOutput> invoke(Call call, CheckIPReputationInput input)
      throws InterruptedException {
    String address = canonicalAddress(input == null ? null : input.ipAddress);
    if (address == null) return branch("defect", FailureKind.VALIDATION);
    String key;
    try {
      key = client.credentials.resolve(call).apiKey.reveal();
      if (!key.matches("[!-~]{1,1024}")) return branch("defect", FailureKind.AUTHENTICATION);
    } catch (java.io.IOException | RuntimeException invalid) {
      return branch("defect", FailureKind.AUTHENTICATION);
    }
    Map<String, List<String>> parameters = new TreeMap<>();
    parameters.put("apikey", Collections.singletonList(key));
    parameters.put("lang", Collections.singletonList("en"));
    parameters.put("resource", Collections.singletonList(address));
    ProviderHttpRequest request =
        ProviderHttpRequest.newBuilder(
                "GET",
                "https://api.threatbook.cn/v3/scene/ip_reputation?"
                    + ProviderHttp.encodeQueryValues(parameters))
            .header("Accept", "application/json")
            .build();
    try {
      return QueryAttempt.branch(
          "found", ThreatBookResponse.fetch(client, request, address), Receipt.empty(), null);
    } catch (ThreatBookResponse.FailureResponse failed) {
      return failed.branch.isEmpty()
          ? QueryAttempt.retry(failure(failed.kind), failed.delay)
          : branch(failed.branch, failed.kind);
    }
  }

  static String canonicalAddress(String input) {
    if (input == null || input.isEmpty() || input.length() > 45 || !input.matches("[A-Fa-f0-9:.]+"))
      return null;
    if (input.contains(".")) {
      String tail = input.substring(input.lastIndexOf(':') + 1);
      String[] octets = tail.split("[.]", -1);
      if (octets.length != 4) return null;
      for (String octet : octets)
        if (!octet.matches("0|[1-9][0-9]{0,2}") || Integer.parseInt(octet) > 255) return null;
      if (!input.contains(":")) return tail;
    }
    if (!input.contains(":")) return null;
    try {
      java.net.InetAddress parsed = java.net.InetAddress.getByName(input);
      if (parsed instanceof java.net.Inet4Address) return parsed.getHostAddress();
      byte[] bytes = parsed.getAddress();
      int[] words = new int[8];
      int best = -1, length = 1, run = 0;
      for (int i = 0; i < 8; i++) {
        words[i] = ((bytes[i * 2] & 255) << 8) | (bytes[i * 2 + 1] & 255);
        run = words[i] == 0 ? run + 1 : 0;
        if (run > length) {
          length = run;
          best = i - run + 1;
        }
      }
      StringBuilder address = new StringBuilder();
      for (int i = 0; i < 8; i++) {
        if (i == best) {
          address.append("::");
          i += length - 1;
          continue;
        }
        if (address.length() > 0 && address.charAt(address.length() - 1) != ':')
          address.append(':');
        address.append(Integer.toHexString(words[i]));
      }
      return address.toString();
    } catch (java.net.UnknownHostException invalid) {
      return null;
    }
  }

  private static QueryAttempt<CheckIPReputationOutput> branch(String branch, FailureKind kind) {
    return QueryAttempt.branch(
        branch,
        new CheckIPReputationOutput(false, "", "", Collections.emptyList()),
        Receipt.empty(),
        failure(kind));
  }

  private static Failure failure(FailureKind kind) {
    return new Failure(
        kind, "threatbook", "checkIPReputation", "ThreatBook IP reputation lookup failed");
  }
}
