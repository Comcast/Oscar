/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.dictionary;

import java.util.Objects;

/** Immutable registry definition with optional, verified numeric editor information. */
public record TlvMetadata(TlvDefinition definition, NumericFormat displayFormat) {
  /**
   * Retain an immutable definition; null displayFormat identifies nonnumeric values.
   *
   * @throws NullPointerException when the definition is absent
   */
  public TlvMetadata {
    Objects.requireNonNull(definition, "definition");
  }
}
