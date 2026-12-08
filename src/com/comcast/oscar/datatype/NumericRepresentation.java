/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.datatype;

import com.fasterxml.jackson.annotation.JsonProperty;

/** Text presentation of a registry-verified numeric byte-array value. */
public enum NumericRepresentation {
  @JsonProperty("hexadecimal")
  HEXADECIMAL,
  @JsonProperty("decimal")
  DECIMAL
}
