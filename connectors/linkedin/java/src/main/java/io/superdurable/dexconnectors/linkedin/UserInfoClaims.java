// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import com.fasterxml.jackson.core.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.Pattern;

final class UserInfoClaims {
  private static final JsonFactory JSON = new JsonFactory();
  private static final String ATOM = "[A-Za-z0-9!#$%&'*+/=?^_`{|}~\\-\\x{80}-\\x{10FFFF}]+";
  private static final Pattern DOT_ATOM = Pattern.compile(ATOM + "(?:\\." + ATOM + ")*");

  private UserInfoClaims() {}

  static ProfileClaims decode(byte[] body) throws IOException {
    try (JsonParser parser = JSON.createParser(decodeUtf8(body))) {
      JsonToken first = parser.nextToken();
      ProfileClaims profile = null;
      if (first == JsonToken.START_OBJECT) profile = decodeObject(parser);
      else if (first != JsonToken.VALUE_NULL) throw invalid();
      if (parser.nextToken() != null) throw invalid();
      return profile;
    }
  }

  private static ProfileClaims decodeObject(JsonParser p) throws IOException {
    String subject = "", name = "", given = "", family = "", email = "", picture = "", locale = "";
    boolean verified = false;
    while (p.nextToken() != JsonToken.END_OBJECT) {
      if (p.currentToken() != JsonToken.FIELD_NAME) throw invalid();
      String key = fold(p.currentName());
      JsonToken token = p.nextToken();
      if (token == JsonToken.VALUE_NULL && !key.equals("locale")) continue;
      switch (key) {
        case "sub":
          subject = string(p);
          break;
        case "name":
          name = bounded(string(p), 256);
          break;
        case "given_name":
          given = bounded(string(p), 128);
          break;
        case "family_name":
          family = bounded(string(p), 128);
          break;
        case "email":
          email = canonicalEmail(string(p));
          break;
        case "email_verified":
          if (token != JsonToken.VALUE_FALSE && token != JsonToken.VALUE_TRUE) throw invalid();
          verified = p.getBooleanValue();
          break;
        case "picture":
          picture = ProfilePicture.fromUserInfo(bounded(string(p), 2048));
          break;
        case "locale":
          locale = locale(p);
          break;
        default:
          p.skipChildren();
      }
    }
    subject = trim(subject);
    if (subject.isEmpty() || subject.getBytes(StandardCharsets.UTF_8).length > 255) return null;
    return new ProfileClaims(subject, name, given, family, email, verified, picture, locale);
  }

  private static String locale(JsonParser p) throws IOException {
    if (p.currentToken() == JsonToken.VALUE_STRING) return bounded(string(p), 64);
    if (p.currentToken() != JsonToken.START_OBJECT) {
      p.skipChildren();
      return "";
    }
    String language = "", country = "";
    boolean valid = true;
    while (p.nextToken() != JsonToken.END_OBJECT) {
      String key = fold(p.currentName());
      JsonToken token = p.nextToken();
      if (!key.equals("language") && !key.equals("country")) {
        p.skipChildren();
        continue;
      }
      if (token == JsonToken.VALUE_NULL) continue;
      if (token != JsonToken.VALUE_STRING) {
        valid = false;
        p.skipChildren();
        continue;
      }
      if (key.equals("language")) language = bounded(string(p), 16);
      else country = bounded(string(p), 16);
    }
    if (!valid) return "";
    return language.isEmpty() ? country : country.isEmpty() ? language : language + "-" + country;
  }

  private static String canonicalEmail(String source) {
    StringBuilder lower = new StringBuilder();
    trim(source).codePoints().map(Character::toLowerCase).forEach(lower::appendCodePoint);
    String email = lower.toString();
    int at = email.lastIndexOf('@');
    if (at <= 0
        || email.getBytes(StandardCharsets.UTF_8).length > 320
        || !DOT_ATOM.matcher(email.substring(0, at)).matches()) return "";
    String host = email.substring(at + 1);
    if (DOT_ATOM.matcher(host).matches()) return email;
    return host.startsWith("[")
            && host.endsWith("]")
            && ProfilePicture.isIpLiteral(host.substring(1, host.length() - 1))
        ? email
        : "";
  }

  private static String fold(String key) {
    return key.replace('\u017f', 's').toLowerCase(Locale.ROOT);
  }

  private static String string(JsonParser p) throws IOException {
    if (p.currentToken() != JsonToken.VALUE_STRING) throw invalid();
    String value = p.getText();
    StringBuilder safe = new StringBuilder();
    value.codePoints().forEach(c -> safe.appendCodePoint(c >= 0xd800 && c <= 0xdfff ? 0xfffd : c));
    return safe.toString();
  }

  private static String bounded(String s, int maximum) {
    s = trim(s);
    int end = 0, size = 0;
    while (end < s.length()) {
      int cp = s.codePointAt(end);
      size += cp <= 127 ? 1 : cp <= 2047 ? 2 : cp <= 65535 ? 3 : 4;
      if (size > maximum) break;
      end += Character.charCount(cp);
    }
    return s.substring(0, end);
  }

  private static String trim(String s) {
    int left = 0, right = s.length();
    while (left < right && space(s.codePointAt(left)))
      left += Character.charCount(s.codePointAt(left));
    while (right > left && space(s.codePointBefore(right)))
      right -= Character.charCount(s.codePointBefore(right));
    return s.substring(left, right);
  }

  private static boolean space(int cp) {
    return Character.isSpaceChar(cp) || cp == 0x85 || (cp >= 9 && cp <= 13);
  }

  // Go replaces each malformed UTF-8 byte independently.
  static String decodeUtf8(byte[] bytes) {
    StringBuilder out = new StringBuilder();
    for (int i = 0; i < bytes.length; ) {
      int first = bytes[i] & 255;
      if (first < 128) {
        out.append((char) first);
        i++;
        continue;
      }
      int width =
          first >= 194 && first <= 223
              ? 2
              : first >= 224 && first <= 239 ? 3 : first >= 240 && first <= 244 ? 4 : 0;
      int cp = first & (width == 2 ? 31 : width == 3 ? 15 : 7);
      boolean valid = width != 0 && i + width <= bytes.length;
      for (int j = 1; valid && j < width; j++) {
        int next = bytes[i + j] & 255;
        valid = next >= 128 && next <= 191;
        cp = (cp << 6) | (next & 63);
      }
      if (!valid
          || cp < (width == 2 ? 128 : width == 3 ? 2048 : 65536)
          || cp > 0x10ffff
          || (cp >= 0xd800 && cp <= 0xdfff)) {
        out.append('\uFFFD');
        i++;
      } else {
        out.appendCodePoint(cp);
        i += width;
      }
    }
    return out.toString();
  }

  private static IOException invalid() {
    return new IOException("Invalid LinkedIn UserInfo response");
  }
}
