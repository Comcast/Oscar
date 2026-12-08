/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.dictionary;

import static org.junit.jupiter.api.Assertions.*;

import java.util.List;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

/** Source-derived TLV 41 cardinality and complete-container regression. */
class DownstreamChannelListRegistryTest {
  @ParameterizedTest
  @ValueSource(strings = {"docsis", "docsis40"})
  void preservesRepeatableContainersAndDefaultScans(String family) {
    var registry = TlvRegistry.forFamily(family);
    assertNotNull(registry.find(List.of(41)), "MULPI C.1.1.22 exists in both editions");
    for (var path : List.of(List.of(41), List.of(41, 1), List.of(41, 2), List.of(41, 3))) {
      assertEquals(-1, registry.find(path).maxInstances(), path.toString());
    }
  }

  @ParameterizedTest
  @ValueSource(strings = {"docsis", "docsis40"})
  void allowsOptionalTimeoutAndChannelTypeTogether(String family) {
    var registry = TlvRegistry.forFamily(family);
    assertNotNull(registry.find(List.of(41, 1)));
    assertEquals(13, registry.find(List.of(41, 1)).lengthMax());
    assertEquals(25, registry.find(List.of(41, 2)).lengthMax());
  }
}
