/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.dictionary;

import com.comcast.oscar.datatype.NumericRepresentation;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;
import java.util.Objects;

/** Registry-owned numeric presentation; independent of the existing binary codec. */
public record NumericFormat(
    Signedness signedness,
    ByteOrder byteOrder,
    Unit unit,
    int widthBytes,
    long minimum,
    long maximum,
    boolean required,
    Long defaultValue,
    List<NumericRepresentation> representations,
    Alignment alignment) {
  /** Supported numeric sign convention. */
  public enum Signedness {
    @JsonProperty("unsigned")
    UNSIGNED
  }

  /** Wire octet order, independent of host architecture. */
  public enum ByteOrder {
    @JsonProperty("big-endian")
    BIG_ENDIAN
  }

  /** Physical quantity represented by the stored unsigned integer. */
  public enum Unit {
    @JsonProperty("seconds")
    SECONDS,
    @JsonProperty("hertz")
    HERTZ
  }

  /** Conditional multiple-of rule selected by a sibling enum in the same parent instance. */
  public record Alignment(long multipleOf, List<Integer> selectorPath, long selectorValue) {
    /**
     * Validate immutable alignment metadata.
     *
     * @throws IllegalArgumentException for an invalid rule or selector path
     */
    public Alignment {
      selectorPath = List.copyOf(selectorPath);
      if (multipleOf <= 0
          || selectorPath.isEmpty()
          || selectorPath.stream().anyMatch(n -> n < 0 || n > 255)
          || selectorValue < 0) {
        throw new IllegalArgumentException("Invalid numeric alignment");
      }
    }
  }

  /**
   * Validate storage and presentation invariants before publishing metadata.
   *
   * @throws IllegalArgumentException for an unrepresentable range, default or representation set
   * @throws NullPointerException for missing required metadata
   */
  public NumericFormat {
    Objects.requireNonNull(signedness, "signedness");
    Objects.requireNonNull(byteOrder, "byteOrder");
    Objects.requireNonNull(unit, "unit");
    representations = List.copyOf(representations);
    if (widthBytes < 1
        || widthBytes > 4
        || minimum < 0
        || maximum < minimum
        || maximum > (1L << (widthBytes * 8)) - 1
        || defaultValue != null && (defaultValue < minimum || defaultValue > maximum)
        || representations.size() != 2
        || !representations.containsAll(List.of(NumericRepresentation.values()))) {
      throw new IllegalArgumentException("Invalid numeric format");
    }
  }
}
