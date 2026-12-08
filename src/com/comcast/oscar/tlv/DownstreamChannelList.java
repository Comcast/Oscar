/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.tlv;

import com.comcast.oscar.datatype.NumericTlvValue;
import com.comcast.oscar.dictionary.Dictionary;
import com.comcast.oscar.dictionary.TlvRegistry;
import java.math.BigInteger;
import java.util.HashMap;
import java.util.List;
import org.json.JSONArray;
import org.json.JSONObject;

/** TLV 41 parent-local cardinality and conditional SC-QAM validation in source order. */
public final class DownstreamChannelList {
  /** One-octet TLV framing limit, independent of a CM's minimum scanning-list capacity. */
  public static final int MAX_PAYLOAD_OCTETS = 255;

  private DownstreamChannelList() {}

  /**
   * Identify TLV 41 and its descendants using absolute compatibility-template paths.
   *
   * @param definition scoped TLV template
   * @return true for a type-41 root or descendant
   */
  public static boolean applies(JSONObject definition) {
    var path = definition.optJSONArray(Dictionary.PARENT_TYPE_LIST);
    return path != null && path.length() > 1 && path.getInt(1) == 41;
  }

  /**
   * Validate actual type-41 instances without injecting defaults or changing their order.
   *
   * @param roots parsed roots; valueless draft fields remain absent on the wire
   * @param registry selected edition's single metadata owner
   * @throws IllegalArgumentException for duplicate singleton attributes or invalid numeric data
   */
  public static void validate(JSONArray roots, TlvRegistry registry) {
    for (Object raw : roots) {
      var root = (JSONObject) raw;
      if (root.getInt(Dictionary.TYPE) == 41) validateParent(root, registry);
    }
  }

  /** Check direct siblings independently for each actual parent instance. */
  private static void validateParent(JSONObject parent, TlvRegistry registry) {
    var children = parent.optJSONArray(Dictionary.SUBTYPE_ARRAY);
    if (children == null) return;
    var counts = new HashMap<Integer, Integer>();
    Long rangeStart = null;
    Long rangeEnd = null;
    JSONObject endDefinition = null;
    for (Object raw : children) {
      var child = (JSONObject) raw;
      var path =
          child.getJSONArray(Dictionary.PARENT_TYPE_LIST).toList().stream()
              .skip(1)
              .map(value -> (Integer) value)
              .toList();
      var definition = registry.find(path);
      int count = counts.merge(child.getInt(Dictionary.TYPE), 1, Integer::sum);
      if (definition != null
          && definition.maxInstances() != -1
          && count > definition.maxInstances()) {
        throw new IllegalArgumentException(
            NumericTlvValue.context(child) + ": repeated singleton attribute");
      }
      var format = registry.numericFormat(path);
      if (format != null && child.has(Dictionary.VALUE)) {
        long value =
            new BigInteger(1, NumericTlvValue.encode(child.get(Dictionary.VALUE).toString(), child))
                .longValueExact();
        if (path.equals(List.of(41, 2, 2))) rangeStart = value;
        if (path.equals(List.of(41, 2, 3))) {
          rangeEnd = value;
          endDefinition = child;
        }
        var alignment = format.alignment();
        if (alignment != null
            && selected(children, alignment.selectorPath(), alignment.selectorValue())
            && value % alignment.multipleOf() != 0) {
          throw new IllegalArgumentException(
              NumericTlvValue.context(child)
                  + ": SC-QAM requires a multiple of "
                  + alignment.multipleOf()
                  + " Hz");
        }
      }
      validateParent(child, registry);
    }
    if (rangeStart != null && rangeStart.equals(rangeEnd)) {
      throw new IllegalArgumentException(
          NumericTlvValue.context(endDefinition)
              + ": start and end must differ; descending ranges are an OSCAR extension");
    }
  }

  /** Resolve a conditional selector in this parent, never in another repeated instance. */
  private static boolean selected(
      JSONArray siblings, List<Integer> selectorPath, long selectorValue) {
    int type = selectorPath.get(selectorPath.size() - 1);
    for (Object raw : siblings) {
      var sibling = (JSONObject) raw;
      if (sibling.getInt(Dictionary.TYPE) == type
          && sibling.has(Dictionary.VALUE)
          && sibling.getLong(Dictionary.VALUE) == selectorValue) return true;
    }
    return false;
  }
}
