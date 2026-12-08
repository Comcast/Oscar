/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.datatype;

import com.comcast.oscar.dictionary.Dictionary;
import com.comcast.oscar.dictionary.NumericFormat;
import com.comcast.oscar.utilities.HexString;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.math.BigInteger;
import java.util.stream.Collectors;
import org.json.JSONObject;

/**
 * Fixed-width integer conversion using the registry-declared payload width; Java remains
 * authoritative.
 */
public final class NumericTlvValue {
  private static final String DECIMAL_PREFIX = "decimal:";
  private static final ObjectMapper MAPPER = new ObjectMapper();

  private NumericTlvValue() {}

  /**
   * Read verified numeric metadata from a compatibility template.
   *
   * @param definition complete leaf definition
   * @return typed numeric metadata, or null for nonnumeric definitions
   * @throws IllegalArgumentException for invalid metadata
   */
  public static NumericFormat format(JSONObject definition) {
    if (!definition.has("displayFormat")) return null;
    try {
      return MAPPER.readValue(
          definition.getJSONObject("displayFormat").toString(), NumericFormat.class);
    } catch (java.io.IOException failure) {
      throw new IllegalArgumentException(
          "Invalid numeric metadata for " + context(definition), failure);
    }
  }

  /**
   * Parse integer decimal or explicit hex with fixed width and unsigned range.
   *
   * @param text source value; the integer codec interprets bare digits as decimal
   * @param definition numeric leaf metadata and diagnostic identity
   * @return independently owned fixed-width big-endian payload
   * @throws IllegalArgumentException for invalid syntax, width or range; includes name and path
   */
  public static byte[] encode(String text, JSONObject definition) {
    NumericFormat format = java.util.Objects.requireNonNull(format(definition), "numeric format");
    try {
      byte[] payload;
      boolean integer = definition.getString(Dictionary.DATA_TYPE).equals("integer");
      boolean explicitHex =
          text.startsWith("[") || text.contains(":") && !text.startsWith(DECIMAL_PREFIX);
      if (text.startsWith(DECIMAL_PREFIX) || integer && !explicitHex) {
        String digits =
            text.startsWith(DECIMAL_PREFIX) ? text.substring(DECIMAL_PREFIX.length()) : text;
        if (!digits.matches("[0-9]+"))
          throw new IllegalArgumentException(
              "expected unsigned decimal digits or explicit hexadecimal");
        BigInteger value = new BigInteger(digits);
        if (value.compareTo(BigInteger.valueOf(format.minimum())) < 0
            || value.compareTo(BigInteger.valueOf(format.maximum())) > 0) {
          throw new IllegalArgumentException(
              "expected unsigned range " + format.minimum() + ".." + format.maximum());
        }
        byte[] magnitude = value.toByteArray();
        payload = new byte[definition.getInt(Dictionary.LENGTH_MAX)];
        int count = Math.min(magnitude.length, payload.length);
        System.arraycopy(
            magnitude, magnitude.length - count, payload, payload.length - count, count);
      } else {
        payload = HexString.parseHex(text);
      }
      if (payload.length != format.widthBytes()) {
        throw new IllegalArgumentException(
            "expected exactly " + format.widthBytes() + " payload octets");
      }
      long value = new BigInteger(1, payload).longValueExact();
      if (value < format.minimum() || value > format.maximum())
        throw new IllegalArgumentException("numeric value outside allowed range");
      return payload;
    } catch (IllegalArgumentException failure) {
      throw new IllegalArgumentException(
          context(definition) + ": " + failure.getMessage(), failure);
    }
  }

  /**
   * Render a numeric value in explicit, reimportable decimal notation.
   *
   * @param definition decoded integer leaf and its fixed-width numeric metadata
   * @return ordinary unsigned decimal without changing the stored template
   * @throws IllegalArgumentException for invalid width or range
   */
  public static String decimal(JSONObject definition) {
    String value =
        new BigInteger(1, encode(definition.get(Dictionary.VALUE).toString(), definition))
            .toString();
    return definition.getString(Dictionary.DATA_TYPE).equals("integer")
        ? value
        : DECIMAL_PREFIX + value;
  }

  /**
   * Convert accepted integer text into a wide native scalar without losing unsigned bits.
   *
   * @param text plain decimal, decimal alias or explicitly delimited hex
   * @param definition fixed-width registry definition
   * @return unsigned value, validated against its declared storage range
   */
  public static long integer(String text, JSONObject definition) {
    return new BigInteger(1, encode(text, definition)).longValueExact();
  }

  /**
   * Render explicit hexadecimal with its complete declared payload width.
   *
   * @param definition decoded integer leaf
   * @return bracketed hex accepted unambiguously by integer input
   */
  public static String hexadecimal(JSONObject definition) {
    return "["
        + com.comcast.oscar.utilities.HexDump.toHexString(
            encode(definition.get(Dictionary.VALUE).toString(), definition))
        + "]";
  }

  /**
   * Identify an offending definition without including configuration values or secrets.
   *
   * @param definition named TLV template
   * @return field name and dotted absolute TLV path
   */
  public static String context(JSONObject definition) {
    var path =
        definition.getJSONArray(Dictionary.PARENT_TYPE_LIST).toList().stream()
            .filter(n -> !n.equals(-1))
            .map(Object::toString)
            .collect(Collectors.joining("."));
    return definition.getString(Dictionary.TLV_NAME) + " (TLV " + path + ")";
  }
}
