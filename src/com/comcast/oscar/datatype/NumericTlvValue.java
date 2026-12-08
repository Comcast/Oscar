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

/** Fixed-width conversion of explicitly numeric byte-array leaves; Java remains authoritative. */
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
   * Parse explicit decimal or strict legacy hex with fixed width and unsigned range.
   *
   * @param text source value; digit-only input retains hexadecimal meaning
   * @param definition numeric leaf metadata and diagnostic identity
   * @return independently owned fixed-width big-endian payload
   * @throws IllegalArgumentException for invalid syntax, width or range; includes name and path
   */
  public static byte[] encode(String text, JSONObject definition) {
    NumericFormat format = java.util.Objects.requireNonNull(format(definition), "numeric format");
    try {
      byte[] payload;
      if (text.startsWith(DECIMAL_PREFIX)) {
        String digits = text.substring(DECIMAL_PREFIX.length());
        if (!digits.matches("[0-9]+"))
          throw new IllegalArgumentException("expected decimal: followed by unsigned digits");
        BigInteger value = new BigInteger(digits);
        if (value.compareTo(BigInteger.valueOf(format.minimum())) < 0
            || value.compareTo(BigInteger.valueOf(format.maximum())) > 0) {
          throw new IllegalArgumentException(
              "expected unsigned range " + format.minimum() + ".." + format.maximum());
        }
        byte[] magnitude = value.toByteArray();
        payload = new byte[format.widthBytes()];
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
   * @param definition decoded numeric leaf retaining its hexadecimal value
   * @return decimal marker and unsigned value without changing the stored template
   * @throws IllegalArgumentException for invalid width or range
   */
  public static String decimal(JSONObject definition) {
    return DECIMAL_PREFIX
        + new BigInteger(1, encode(definition.get(Dictionary.VALUE).toString(), definition));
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
