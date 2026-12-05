/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.python;

import static com.comcast.oscar.configurationfile.ConfigurationFileTypeConstants.*;

import com.comcast.oscar.dictionary.TlvDictionary;

/** Stable adapter editions; numeric codes come from the existing Java authority. */
public enum ConfigurationType {
  DOCSIS_1_0(
      "docsis-1.0",
      DOCSIS_10_CONFIGURATION_TYPE,
      "Docsis",
      TlvDictionary.DOCSIS_DICTIONARY_TABLE_NAME),
  DOCSIS_1_1(
      "docsis-1.1",
      DOCSIS_11_CONFIGURATION_TYPE,
      "Docsis",
      TlvDictionary.DOCSIS_DICTIONARY_TABLE_NAME),
  DOCSIS_2_0(
      "docsis-2.0",
      DOCSIS_20_CONFIGURATION_TYPE,
      "Docsis",
      TlvDictionary.DOCSIS_DICTIONARY_TABLE_NAME),
  DOCSIS_3_0(
      "docsis-3.0",
      DOCSIS_30_CONFIGURATION_TYPE,
      "Docsis",
      TlvDictionary.DOCSIS_DICTIONARY_TABLE_NAME),
  DOCSIS_3_1(
      "docsis-3.1",
      DOCSIS_31_CONFIGURATION_TYPE,
      "Docsis",
      TlvDictionary.DOCSIS_DICTIONARY_TABLE_NAME),
  DOCSIS_4_0(
      "docsis-4.0",
      DOCSIS_40_CONFIGURATION_TYPE,
      "Docsis-4.0",
      TlvDictionary.DOCSIS_40_DICTIONARY_TABLE_NAME),
  DPOE_1_0(
      "dpoe-1.0", DPOE_10_CONFIGURATION_TYPE, "DPoE", TlvDictionary.DPOE_DICTIONARY_TABLE_NAME),
  DPOE_2_0(
      "dpoe-2.0", DPOE_20_CONFIGURATION_TYPE, "DPoE", TlvDictionary.DPOE_DICTIONARY_TABLE_NAME),
  DPOG_1_0(
      "dpog-1.0", DPOG_10_CONFIGURATION_TYPE, "DPoG", TlvDictionary.DPOG_DICTIONARY_TABLE_NAME),
  PACKETCABLE_1_0(
      "packetcable-1.0",
      PKT_CABLE_10_CONFIGURATION_TYPE,
      "PacketCable-1.0",
      TlvDictionary.PACKET_CABLE_DICTIONARY_TABLE_NAME),
  PACKETCABLE_1_5(
      "packetcable-1.5",
      PKT_CABLE_15_CONFIGURATION_TYPE,
      "PacketCable-1.5",
      TlvDictionary.PACKET_CABLE_15_DICTIONARY_TABLE_NAME),
  PACKETCABLE_2_0(
      "packetcable-2.0",
      PKT_CABLE_20_CONFIGURATION_TYPE,
      "PacketCable-2.0",
      TlvDictionary.PACKET_CABLE_DICTIONARY_TABLE_NAME);

  final String wireName;
  final int code;
  final String header;
  final String dictionary;

  ConfigurationType(String wireName, int code, String header, String dictionary) {
    this.wireName = wireName;
    this.code = code;
    this.header = header;
    this.dictionary = dictionary;
  }

  /**
   * Returns the explicit edition identity shared with Python ConfigType.
   *
   * @return stable wire string, independent of enum ordinal; for example docsis-3.1
   */
  public String wireName() {
    return wireName;
  }

  /**
   * Returns the existing configuration engine constant for this edition.
   *
   * @return code from ConfigurationFileTypeConstants, never the enum ordinal
   */
  public int code() {
    return code;
  }

  static ConfigurationType fromCode(int code) {
    for (ConfigurationType type : values()) {
      if (type.code == code) {
        return type;
      }
    }
    throw new IllegalArgumentException("Unsupported configuration edition");
  }
}
