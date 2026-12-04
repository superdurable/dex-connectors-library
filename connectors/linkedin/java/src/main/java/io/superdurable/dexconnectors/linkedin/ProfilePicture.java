// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import java.io.ByteArrayOutputStream;
import java.net.InetAddress;
import java.net.UnknownHostException;
import java.nio.charset.StandardCharsets;

final class ProfilePicture {
  private enum Part {
    HOST,
    PATH,
    FRAGMENT
  }

  private ProfilePicture() {}

  static String fromUserInfo(String input) {
    if (!input.regionMatches(true, 0, "https://", 0, 8)) return "";
    String[] fragment = input.substring(8).split("#", 2);
    if (fragment[0].chars().anyMatch(c -> c < 32 || c == 127)) return "";
    String[] query = fragment[0].split("\\?", 2);
    String[] path = query[0].split("/", 2);
    if (path[0].isEmpty() || path[0].contains("@")) return "";
    try {
      String host = component(path[0], Part.HOST);
      if (host.startsWith("[")) {
        int close = host.indexOf(']');
        if (close < 2 || !host.substring(close + 1).matches("(:[0-9]*)?")) return "";
        String literal = host.substring(1, close).split("%25", 2)[0];
        if (!literal.contains(":") || !isIpLiteral(literal)) return "";
      } else {
        String[] hostPort = host.split(":", 2);
        if (hostPort[0].isEmpty()
            || host.indexOf('[') >= 0
            || host.indexOf(']') >= 0
            || (hostPort.length == 2 && !hostPort[1].matches("[0-9]*"))) return "";
      }
      return "https://"
          + host
          + (path.length == 2 ? "/" + component(path[1], Part.PATH) : "")
          + (query.length == 2 ? "?" + query[1] : "")
          + (fragment.length == 2 && !fragment[1].isEmpty()
              ? "#" + component(fragment[1], Part.FRAGMENT)
              : "");
    } catch (IllegalArgumentException invalid) {
      return "";
    }
  }

  static boolean isIpLiteral(String value) {
    if (value.indexOf(':') >= 0) {
      if (!value.matches("[0-9a-fA-F:.]+")) return false;
      try {
        InetAddress.getByName(value);
        return true;
      } catch (UnknownHostException invalid) {
        return false;
      }
    }
    String[] octets = value.split("\\.", -1);
    if (octets.length != 4) return false;
    for (String octet : octets)
      if (!octet.matches("0|[1-9][0-9]{0,2}") || Integer.parseInt(octet) > 255) return false;
    return true;
  }

  private static String component(String raw, Part part) {
    byte[] bytes = raw.getBytes(StandardCharsets.UTF_8);
    ByteArrayOutputStream decoded = new ByteArrayOutputStream();
    boolean preserve = part != Part.HOST;
    for (int i = 0; i < bytes.length; i++) {
      int c = bytes[i] & 255;
      if (c == '%') {
        if (i + 2 >= bytes.length) throw new IllegalArgumentException();
        int high = Character.digit((char) bytes[++i], 16),
            low = Character.digit((char) bytes[++i], 16);
        if (high < 0 || low < 0) throw new IllegalArgumentException();
        c = high * 16 + low;
        if (part == Part.HOST && c < 128 && c != '%') throw new IllegalArgumentException();
      } else {
        if (part == Part.HOST && c < 128 && !allowed(c, part)) throw new IllegalArgumentException();
        preserve &= allowed(c, part) || "!$&'()*+,;=:@[]".indexOf(c) >= 0;
      }
      decoded.write(c);
    }
    if (preserve) return raw;
    StringBuilder out = new StringBuilder();
    String digits = "0123456789ABCDEF";
    for (byte b : decoded.toByteArray()) {
      int c = b & 255;
      if (allowed(c, part)) out.append((char) c);
      else out.append('%').append(digits.charAt(c >>> 4)).append(digits.charAt(c & 15));
    }
    return out.toString();
  }

  private static boolean allowed(int c, Part part) {
    if (c >= 'A' && c <= 'Z'
        || c >= 'a' && c <= 'z'
        || c >= '0' && c <= '9'
        || "-_.~".indexOf(c) >= 0) return true;
    switch (part) {
      case HOST:
        return "!$&'()*+,;=:[]<>\"".indexOf(c) >= 0;
      case PATH:
        return "$&+,/:;=@".indexOf(c) >= 0;
      default:
        return "$&+,/:;=?@!()*".indexOf(c) >= 0;
    }
  }
}
