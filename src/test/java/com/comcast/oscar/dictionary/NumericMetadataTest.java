/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.dictionary;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.ByteArrayInputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;
import org.json.JSONObject;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

/** Catalog compatibility, metadata shape and strict numeric contract checks. */
class NumericMetadataTest {
  @ParameterizedTest
  @ValueSource(strings = {"docsis", "docsis40"})
  void publishesOnlySevenVerifiedLeavesWithImmutableMetadata(String family) throws Exception {
    var registry = TlvRegistry.forFamily(family);
    var metadata = registry.metadata();
    var numeric = metadata.stream().filter(m -> m.displayFormat() != null).toList();
    assertEquals(7, numeric.size());
    for (var item : numeric) {
      var format = item.displayFormat();
      assertEquals("byte_array", item.definition().codec());
      assertEquals(item.definition().lengthMin(), format.widthBytes());
      assertEquals((1L << format.widthBytes() * 8) - 1, format.maximum());
      assertEquals(0, format.minimum());
      assertEquals(
          format,
          new ObjectMapper()
              .readValue(new ObjectMapper().writeValueAsString(format), NumericFormat.class));
      assertThrows(UnsupportedOperationException.class, () -> format.representations().clear());
      assertTrue(registry.template(item.definition().path()).has("displayFormat"));
    }
    assertThrows(UnsupportedOperationException.class, () -> metadata.clear());
    for (var path :
        List.of(
            List.of(41), List.of(41, 1), List.of(41, 2), List.of(41, 1, 3), List.of(41, 2, 5))) {
      assertNull(registry.numericFormat(path), path.toString());
    }
    assertNull(registry.numericFormat(List.of(41, 3)).defaultValue());
    assertEquals(0L, registry.numericFormat(List.of(41, 1, 1)).defaultValue());
    assertEquals(62500, registry.numericFormat(List.of(41, 1, 2)).alignment().multipleOf());
    assertNull(registry.numericFormat(List.of(41, 2, 4)).alignment());
    assertTrue(
        TlvRegistry.forFamily("packetcable").metadata().stream()
            .allMatch(m -> m.displayFormat() == null));
  }

  @Test
  void numericRecordAndSchemaHaveExactlyTheSameFields() throws Exception {
    var defs =
        new JSONObject(Files.readString(Path.of("docs/references/tlv-registry.schema.json")))
            .getJSONObject("$defs");
    for (var shape : List.of(NumericFormat.class, NumericFormat.Alignment.class)) {
      Set<String> fields =
          Arrays.stream(shape.getRecordComponents())
              .map(c -> c.getName())
              .collect(Collectors.toSet());
      var schema =
          defs.getJSONObject(shape == NumericFormat.class ? "numericFormat" : "numericAlignment");
      assertEquals(fields, schema.getJSONObject("properties").keySet());
      assertEquals(fields, Set.copyOf(schema.getJSONArray("required").toList()));
      assertFalse(schema.getBoolean("additionalProperties"));
    }
  }

  @ParameterizedTest
  @ValueSource(
      strings = {
        "width",
        "range",
        "default",
        "codec",
        "container",
        "selector",
        "enum",
        "null",
        "missing",
        "unknown",
        "representations"
      })
  void rejectsInvalidPresentationMetadataAtLoad(String fault) throws Exception {
    var document = new JSONObject(Files.readString(Path.of("res/tlv-registry/docsis40.json")));
    JSONObject leaf = null;
    JSONObject container = null;
    for (Object raw : document.getJSONArray("definitions")) {
      var entry = (JSONObject) raw;
      if (entry.getJSONArray("path").toString().equals("[41,1,2]")) leaf = entry;
      if (entry.getJSONArray("path").toString().equals("[41,1]")) container = entry;
    }
    var format = leaf.getJSONObject("displayFormat");
    switch (fault) {
      case "width" -> format.put("widthBytes", 2);
      case "range" -> format.put("maximum", 4294967296L);
      case "default" -> format.put("defaultValue", -1);
      case "codec" -> leaf.put("codec", "integer");
      case "container" -> container.put("displayFormat", format);
      case "selector" -> format.getJSONObject("alignment").put("selectorPath", List.of(41, 2, 5));
      case "enum" -> format.put("unit", "volts");
      case "null" -> format.put("unit", JSONObject.NULL);
      case "missing" -> format.remove("minimum");
      case "unknown" -> format.put("radix", 10);
      case "representations" -> format.put("representations", List.of("decimal", "decimal"));
      default -> fail(fault);
    }
    var input = new ByteArrayInputStream(document.toString().getBytes(StandardCharsets.UTF_8));
    assertThrows(Exception.class, () -> TlvRegistry.read(input, "docsis40", "invalid"));
  }
}
