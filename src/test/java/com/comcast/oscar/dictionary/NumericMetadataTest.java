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
    var numeric =
        metadata.stream()
            .filter(m -> m.displayFormat() != null && m.definition().path().getFirst() == 41)
            .toList();
    assertEquals(7, numeric.size());
    for (var item : numeric) {
      var format = item.displayFormat();
      assertEquals("integer", item.definition().codec());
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
        "byteArrayCodec",
        "container",
        "selector",
        "enum",
        "null",
        "missing",
        "unknown",
        "representations",
        "nullScalar",
        "stringScalar",
        "nullBoolean",
        "stringBoolean",
        "numericEnum"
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
      case "nullBoolean" -> format.put("required", JSONObject.NULL);
      case "stringBoolean" -> format.put("required", "true");
      case "numericEnum" -> format.put("signedness", 0);
      case "nullScalar" -> format.put("minimum", JSONObject.NULL);
      case "stringScalar" -> format.put("maximum", "4294967295");
      case "width" -> format.put("widthBytes", 2);
      case "range" -> format.put("maximum", 4294967296L);
      case "default" -> format.put("defaultValue", -1);
      case "codec" -> leaf.put("codec", "string");
      case "byteArrayCodec" -> leaf.put("codec", "byte_array");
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
    assertThrows(
        Exception.class,
        () ->
            TlvRegistry.read(
                input,
                "docsis40",
                "invalid",
                name -> Files.newInputStream(Path.of("res/tlv-registry", name))));
  }

  @Test
  void attachedServiceMetadataPrefixesSelectorsAndRetainsBaseFormats() throws Exception {
    var base = new JSONObject(Files.readString(Path.of("res/tlv-registry/docsis40.json")));
    var parent =
        new JSONObject()
            .put("path", List.of(240))
            .put("name", "NumericService")
            .put("codec", "byte_array")
            .put("lengthMin", 0)
            .put("lengthMax", 255)
            .put("lengthBytes", 1)
            .put("supportedVersion", "4.0")
            .put("maxInstances", 1)
            .put("description", "Synthetic attachment")
            .put("reference", "numeric-service.json");
    base.getJSONArray("definitions").put(parent);
    var service =
        new JSONObject()
            .put("formatVersion", 1)
            .put("family", "synthetic")
            .put("edition", "lab")
            .put("sourceSha256", "0".repeat(64))
            .put("parentPath", List.of(240));
    var children = new org.json.JSONArray();
    for (var source : List.of(List.of(41, 1), List.of(41, 1, 2), List.of(41, 1, 3))) {
      JSONObject copy = new JSONObject(TlvRegistry.forFamily("docsis").template(source).toString());
      var definition = TlvRegistry.forFamily("docsis").find(source);
      var row =
          new JSONObject()
              .put("path", source.subList(1, source.size()))
              .put("name", definition.name())
              .put("codec", definition.codec())
              .put("lengthMin", definition.lengthMin())
              .put("lengthMax", definition.lengthMax())
              .put("lengthBytes", definition.lengthBytes())
              .put("supportedVersion", definition.supportedVersion())
              .put("maxInstances", definition.maxInstances())
              .put("description", definition.description());
      if (copy.has("displayFormat")) {
        var format = copy.getJSONObject("displayFormat");
        format.getJSONObject("alignment").put("selectorPath", List.of(1, 3));
        row.put("displayFormat", format);
      }
      children.put(row);
    }
    service.put("definitions", children);
    try (var input = new ByteArrayInputStream(base.toString().getBytes(StandardCharsets.UTF_8))) {
      var registry =
          TlvRegistry.read(
              input,
              "docsis40",
              "synthetic composition",
              name ->
                  name.equals("numeric-service.json")
                      ? new ByteArrayInputStream(
                          service.toString().getBytes(StandardCharsets.UTF_8))
                      : Files.newInputStream(Path.of("res/tlv-registry", name)));
      var format = registry.numericFormat(List.of(240, 1, 2));
      assertNotNull(format);
      assertEquals(List.of(240, 1, 3), format.alignment().selectorPath());
      assertEquals(9, registry.metadata().stream().filter(m -> m.displayFormat() != null).count());
      assertEquals(
          List.of(41, 1, 3),
          TlvRegistry.forFamily("docsis40")
              .numericFormat(List.of(41, 1, 2))
              .alignment()
              .selectorPath());
      assertThrows(
          UnsupportedOperationException.class, () -> format.alignment().selectorPath().clear());
    }
  }
}
