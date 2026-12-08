/*
 * Copyright 2015 - 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.tlv;

import com.comcast.oscar.ber.OIDBERConversion;
import com.comcast.oscar.datatype.DataTypeDictionaryReference;
import com.comcast.oscar.datatype.DataTypeFormatConversion;
import com.comcast.oscar.dictionary.Dictionary;
import com.comcast.oscar.utilities.HexString;
import com.comcast.oscar.utilities.JSONTools;
import java.util.Map;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/** Assemble independent dictionary instances in their declared wire order. */
public class TlvAssembler extends TlvBuilder {
  // Log4J2 logging
  private static final Logger logger = LogManager.getLogger(TlvAssembler.class);

  private JSONArray jaTlvDictionary = null;

  /**
   * Encode supplied populated templates, preserving independent repeated instances.
   *
   * @param jaTlvDictionary ordered mutable dictionary instances with optional values
   * @throws IllegalArgumentException for invalid numeric widths, ranges or framing
   */
  public TlvAssembler(JSONArray jaTlvDictionary) {

    super();

    this.jaTlvDictionary = jaTlvDictionary;

    convertJSONToTLV();
  }

  /** Create an empty assembler for compatibility with existing builder callers. */
  public TlvAssembler() {}

  /**
   * Inspect the retained input dictionary without modifying encoded bytes.
   *
   * @return JSON text of the supplied instance array
   * @throws NullPointerException when this is an empty compatibility assembler
   */
  public String toJSONArray() {
    return jaTlvDictionary.toString();
  }

  /** Convert a JSONArray to TLV to buffer */
  private void convertJSONToTLV() {

    TlvBuilder tbLocalBuilder = new TlvBuilder();

    // Cycle thru JSON Array and inspect each JSON Object
    for (int iJsonArrayIndex = 0; iJsonArrayIndex < jaTlvDictionary.length(); iJsonArrayIndex++) {

      logger.debug(
          "+--------------------------------JSON-ARRAY-INDEX:"
              + " {}--------------------------------------------+",
          iJsonArrayIndex);

      JSONObject joTlvDictionary = null;

      try {
        joTlvDictionary = jaTlvDictionary.getJSONObject(iJsonArrayIndex);
      } catch (JSONException e1) {
        e1.printStackTrace();
      }

      try {

        // Check to see if this object have SubTypes , if so go into SubType Array
        if (joTlvDictionary.getBoolean(Dictionary.ARE_SUBTYPES)) {

          logger.debug("TlvAssembler.convertJSONToTLV: TRUE-SUBTYPES: {}", joTlvDictionary);

          // If this is the start of the array, I need only advance 2 bytes to the next Type
          tbLocalBuilder.add(
              buildTlvFromTlvDictionary(joTlvDictionary.getJSONArray(Dictionary.SUBTYPE_ARRAY)));

          // Add TopLevel TLV Type
          try {
            tbLocalBuilder = encapsulate(joTlvDictionary, tbLocalBuilder);
          } catch (TlvException e) {
            e.printStackTrace();
          }

          // Add to Superclass TlvBuilder
          super.add(tbLocalBuilder.clone());

          // Clean up
          tbLocalBuilder.clear();

        } else {

          logger.debug("TlvAssembler.convertJSONToTLV: FALSE-SUBTYPES: {}", joTlvDictionary);

          // Add to Superclass TlvBuilder//
          super.add(buildTlvFromTlvDictionary(joTlvDictionary));
        }

      } catch (JSONException e) {
        e.printStackTrace();
      }
    }
  }

  /**
   * @param jaTlvDictionary JSONArray of Dictionary
   * @return TlvBuilder
   */
  private TlvBuilder buildTlvFromTlvDictionary(JSONArray jaTlvDictionary) {

    TlvBuilder tbLocalTlvBuilderFinal = new TlvBuilder();

    TlvBuilder tbLocalTlvBuilder = new TlvBuilder();

    // Cycle thru JSON Array and inspect each JSON Object
    for (int iJsonArrayIndex = 0; iJsonArrayIndex < jaTlvDictionary.length(); iJsonArrayIndex++) {

      logger.debug(
          "+--------------------------------JSON-ARRAY-INDEX:"
              + " {}--------------------------------------------+",
          iJsonArrayIndex);

      JSONObject joTlvDictionary = null;

      try {
        joTlvDictionary = jaTlvDictionary.getJSONObject(iJsonArrayIndex);
      } catch (JSONException e1) {
        e1.printStackTrace();
      }

      try {

        // Check to see if this object have SubTypes , if so go into SubType Array
        if (joTlvDictionary.getBoolean(Dictionary.ARE_SUBTYPES)) {

          // Get Type Value to later prefix
          int iTypeLocal = joTlvDictionary.getInt(Dictionary.TYPE);

          if (logger.isDebugEnabled())
            logger.debug(
                "SUB-TYPE-ARRAY-TRUE: -> Type: "
                    + joTlvDictionary.getString(Dictionary.TYPE)
                    + " -> "
                    + joTlvDictionary.getString(Dictionary.TLV_NAME));

          // If this is the start of the array, I need only advance 2 bytes to the next Type
          tbLocalTlvBuilder.add(
              buildTlvFromTlvDictionary(joTlvDictionary.getJSONArray(Dictionary.SUBTYPE_ARRAY)));

          if (tbLocalTlvBuilder.length() != 0) {

            if (logger.isDebugEnabled())
              logger.debug(
                  "TlvAssembler.buildTlvFromTlvDictionary:"
                      + " -> TLV-NAME: "
                      + joTlvDictionary.getString(Dictionary.TLV_NAME)
                      + " -> tbLocalTlvBuilder.length: "
                      + tbLocalTlvBuilder.length());

            try {
              tbLocalTlvBuilder = encapsulate(joTlvDictionary, tbLocalTlvBuilder);
            } catch (TlvException e) {
              e.printStackTrace();
            }
          }

          // Aggregate to final TLV Build
          tbLocalTlvBuilderFinal.add(tbLocalTlvBuilder);

          // Clean up previous TLV Builds
          tbLocalTlvBuilder.clear();

        } else {

          if (logger.isDebugEnabled())
            logger.debug(
                "SUB-TYPE-ARRAY-TRUE: -> Type: "
                    + joTlvDictionary.getString(Dictionary.TYPE)
                    + " -> "
                    + joTlvDictionary.getString(Dictionary.TLV_NAME));

          // If this is the start of the array, I need only advance 2 bytes to the next Type
          tbLocalTlvBuilder.add(buildTlvFromTlvDictionary(joTlvDictionary));

          // Aggregate to final TLV Build
          tbLocalTlvBuilderFinal.add(tbLocalTlvBuilder);

          // Clean up previous TLV Builds
          tbLocalTlvBuilder.clear();
        }

      } catch (JSONException e) {
        e.printStackTrace();
      }
    }

    logger.debug(
        () ->
            "TlvAssembler.buildTlvFromTlvDictionary().tbLocalTlvBuilderFinal: "
                + tbLocalTlvBuilderFinal.toStringSeperation(":"));

    return tbLocalTlvBuilderFinal;
  }

  /**
   * @param joTlvDictionary
   * @return TlvBuilder
   * @throws JSONException
   */
  private static TlvBuilder encapsulate(JSONObject definition, TlvBuilder value)
      throws TlvException {
    int type = definition.getInt(Dictionary.TYPE);
    if (DocsisVendorExtension.applies(definition) && value.length() > TlvBuilder.MAX_TLV_LENGTH) {
      throw new IllegalArgumentException("DOCSIS extension exceeds its one-byte payload limit");
    }
    if (DownstreamChannelList.applies(definition)
        && value.length() > DownstreamChannelList.MAX_PAYLOAD_OCTETS) {
      throw new IllegalArgumentException(
          com.comcast.oscar.datatype.NumericTlvValue.context(definition)
              + ": container exceeds 255 payload octets");
    }
    if (definition.getInt(Dictionary.BYTE_LENGTH) == 1) {
      value.encapsulateTlv(type);
      return value;
    }
    var binding = new TlvVariableBinding();
    binding.add(type, value.toByteArray(), definition.getInt(Dictionary.BYTE_LENGTH));
    var result = new TlvBuilder();
    result.add(binding);
    return result;
  }

  private TlvBuilder buildTlvFromTlvDictionary(JSONObject joTlvDictionary) throws JSONException {

    logger.debug(() -> "TlvAssembler.buildTlvFromTlvDictionary(jo): " + joTlvDictionary.toString());
    logger.debug(() -> "TlvAssembler.buildTlvFromTlvDictionary.super: " + super.toString());

    TlvBuilder tbLocalTlvBuilder = new TlvBuilder();

    // Need to determine if there is a Value in the Object
    if (joTlvDictionary.has(Dictionary.VALUE)) {

      // Get TLV Value Length
      int iTlvValueLength = joTlvDictionary.getInt(Dictionary.LENGTH_MAX);

      // Get the DataTpe
      String sDataType = joTlvDictionary.getString(Dictionary.DATA_TYPE);

      // Get Type
      int iType = joTlvDictionary.getInt(Dictionary.TYPE);

      /*
       * 140320 -mgarcia
       * 	Issue found with submitting no value for the Value Tag.
       * 	Only Strings will be allowed to have no Value
       * 	Else Return an empty TlvBuilder Object
       */
      Object oValue = joTlvDictionary.get(Dictionary.VALUE);
      if ((oValue instanceof String)
          && (((String) oValue).matches("\\s*"))
          && (!sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_STRING_NULL_TERMINATED))
          && (!sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_STRING))
          && !DocsisVendorExtension.isRaw(joTlvDictionary)) {
        return tbLocalTlvBuilder;
      }

      // Determine how to encode the value
      if (sDataType.equals("unsigned_integer")) {
        java.math.BigInteger value =
            new java.math.BigInteger(joTlvDictionary.get(Dictionary.VALUE).toString());
        if (value.signum() < 0 || value.bitLength() > iTlvValueLength * 8) {
          throw new IllegalArgumentException(
              "Unsigned TLV value exceeds " + iTlvValueLength + " octets");
        }
        byte[] magnitude = value.toByteArray();
        byte[] encoded = new byte[iTlvValueLength];
        int count = Math.min(encoded.length, magnitude.length);
        System.arraycopy(
            magnitude, magnitude.length - count, encoded, encoded.length - count, count);
        try {
          tbLocalTlvBuilder.add(iType, new HexString(encoded));
        } catch (TlvException failure) {
          throw new IllegalArgumentException("Cannot encode unsigned TLV " + iType, failure);
        }
      } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_INTEGER)) {
        if (joTlvDictionary.has("displayFormat")) {
          byte[] payload =
              com.comcast.oscar.datatype.NumericTlvValue.encode(
                  joTlvDictionary.get(Dictionary.VALUE).toString(), joTlvDictionary);
          try {
            tbLocalTlvBuilder.add(joTlvDictionary.getInt(Dictionary.TYPE), payload);
          } catch (TlvException failure) {
            throw new IllegalArgumentException(
                com.comcast.oscar.datatype.NumericTlvValue.context(joTlvDictionary)
                    + ": cannot encode numeric payload",
                failure);
          }
          return tbLocalTlvBuilder;
        }

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary().DATA_TYPE_INTEGER: "
                    + tbLocalTlvBuilder.toString());

        // Get Integer Value
        int iTlvValue = joTlvDictionary.getInt(Dictionary.VALUE);

        // Convert Integer to Byte Array
        HexString hsTlvValue = new HexString();
        hsTlvValue.add(iTlvValue);

        // PADD If Necessary
        hsTlvValue.prefixNullPaddToLength(iTlvValueLength);

        // Add Integer TLV
        try {
          tbLocalTlvBuilder.add(iType, hsTlvValue);
        } catch (TlvException e) {
          e.printStackTrace();
        }

        logger.debug(() -> "DATA_TYPE_INTEGER: " + tbLocalTlvBuilder.toString());

      } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_OID)) {

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary().DATA_TYPE_OID: "
                    + tbLocalTlvBuilder.toString());

        // Convert JSONObject to Map
        // Map<String,Object> msoOidDataTypeValue =
        // JSONTools.toMap(joTlvDictionary.getJSONObject(Dictionary.VALUE));

        JSONArray ja = joTlvDictionary.getJSONArray(Dictionary.VALUE);

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary()->ja.getJSONObject(0): "
                    + ja.getJSONObject(0).toString());

        Map<String, Object> msoOidDataTypeValue = JSONTools.toMap(ja.getJSONObject(0));

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary().msoODV: "
                    + msoOidDataTypeValue.toString());

        OIDBERConversion obcOidDataTypeValue = new OIDBERConversion(msoOidDataTypeValue);

        if (joTlvDictionary.getInt(Dictionary.BYTE_LENGTH) > 1) {

          // In this case, this is using an Extended SNMP OID and create a VarBind TLV
          TlvVariableBinding tvbLocal = new TlvVariableBinding();

          // Build Extended OID to TlvVariableBinding
          try {
            tvbLocal.add(
                joTlvDictionary.getInt(Dictionary.TYPE),
                obcOidDataTypeValue.getBER(),
                joTlvDictionary.getInt(Dictionary.BYTE_LENGTH));
          } catch (TlvException e) {
            e.printStackTrace();
          } catch (Exception e) {
            e.printStackTrace();
          }

          // Added TlvVariableBinding to TlvBuilder
          tbLocalTlvBuilder.add(tvbLocal);

        } else {
          // ADD OID TLV
          try {
            tbLocalTlvBuilder.add(
                joTlvDictionary.getInt(Dictionary.TYPE), obcOidDataTypeValue.getBER());
          } catch (Exception e) {
            e.printStackTrace();
          }
        }

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary() -> DATA_TYPE_OID: "
                    + tbLocalTlvBuilder.toString());

      } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_BYTE_ARRAY)) {

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary().DATA_TYPE_BYTE_ARRAY: "
                    + tbLocalTlvBuilder.toString());

        // Get String Value HEX String
        String sTlvValue = joTlvDictionary.getString(Dictionary.VALUE);

        // Convert Integer to Byte Array
        HexString hsTlvValue = new HexString(HexString.toByteArray(sTlvValue));

        // Add Integer TLV
        try {
          if (DocsisVendorExtension.isRaw(joTlvDictionary)) {
            // Opaque zero-length children are data, not valueless template placeholders.
            tbLocalTlvBuilder.add(iType, hsTlvValue);
          } else {
            tbLocalTlvBuilder.add(iType, hsTlvValue.toByteArray());
          }
        } catch (TlvException e) {
          e.printStackTrace();
        }

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary() -> DATA_TYPE_BYTE_ARRAY: "
                    + tbLocalTlvBuilder.toString());

      } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_STRING_NULL_TERMINATED)) {

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary().DATA_TYPE_STRING_NULL_TERMINATED: "
                    + tbLocalTlvBuilder.toString());

        // Get String Value HEX String
        String sTlvValue = joTlvDictionary.getString(Dictionary.VALUE);

        // Convert Integer to Byte Array
        HexString hsTlvValue = new HexString();

        // Append Null Terminates at the end of the string
        hsTlvValue.add(sTlvValue, true);

        // Add Integer TLV
        try {
          tbLocalTlvBuilder.add(iType, hsTlvValue.toByteArray());
        } catch (TlvException e) {
          e.printStackTrace();
        }

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary() -> DATA_TYPE_STRING_NULL_TERMINATED: "
                    + tbLocalTlvBuilder.toString());

      } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_STRING)) {

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary().DATA_TYPE_STRING: "
                    + tbLocalTlvBuilder.toString());

        // Get String Value HEX String
        String sTlvValue = joTlvDictionary.getString(Dictionary.VALUE);

        // Convert String to HexString
        HexString hsTlvValue = new HexString();
        hsTlvValue.add(sTlvValue);

        // Add Integer TLV
        try {
          tbLocalTlvBuilder.add(iType, hsTlvValue.toByteArray());
        } catch (TlvException e) {
          e.printStackTrace();
        }

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary() -> DATA_TYPE_STRING: "
                    + tbLocalTlvBuilder.toString());

      } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_MULTI_TLV_BYTE_ARRAY)) {

        logger.debug(
            () ->
                "Type: "
                    + iType
                    + " -> TlvBuilder.buildTlvFromTlvDictionary().DATA_TYPE_MULTI_TLV_BYTE_ARRAY: "
                    + tbLocalTlvBuilder.toString());

        // Get String Value HEX String
        String sTlvValue = joTlvDictionary.getString(Dictionary.VALUE);

        // Convert Integer to Byte Array
        HexString hsTlvValue = new HexString(HexString.toByteArray(sTlvValue));

        // Add Byte Array TLV
        try {
          tbLocalTlvBuilder.add(iType, hsTlvValue.toByteArray());
        } catch (TlvException e) {
          e.printStackTrace();
        }

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary() -> DATA_TYPE_MULTI_TLV_BYTE_ARRAY: "
                    + tbLocalTlvBuilder.toString());

      } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_STRING_BITS)) {

        // Get String Value HEX String
        String sTlvValue = joTlvDictionary.getString(Dictionary.VALUE);

        logger.debug(
            "TlvAssembler.buildTlvFromTlvDictionary() -> DATA_TYPE_STRING_BITS: {}", sTlvValue);

        // Convert Integer to Byte Array
        HexString hsTlvValue =
            new HexString(DataTypeFormatConversion.binaryBitMaskToByteArray(sTlvValue));

        // Add Byte Array TLV
        try {
          tbLocalTlvBuilder.add(iType, hsTlvValue.toByteArray());
        } catch (TlvException e) {
          e.printStackTrace();
        }

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary() -> DATA_TYPE_STRING_BITS: "
                    + tbLocalTlvBuilder.toString());

      } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_DOUBLE_BYTE_ARRAY)) {

        // Get String Value HEX String
        String sTlvValue = joTlvDictionary.getString(Dictionary.VALUE);

        // Convert Integer to Byte Array
        HexString hsTlvValue = new HexString(DataTypeFormatConversion.doubleByteArray(sTlvValue));

        // Add Byte Array TLV
        try {
          tbLocalTlvBuilder.add(iType, hsTlvValue.toByteArray());
        } catch (TlvException e) {
          e.printStackTrace();
        }

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary() -> DATA_TYPE_DOUBLE_BYTE_ARRAY: "
                    + tbLocalTlvBuilder.toString());

      } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_BYTE_ARRAY_IPV4_ADDR)
          || sDataType.equals("byte_array_inet_address")) {

        // Get String Value HEX String
        String sTlvValue = joTlvDictionary.getString(Dictionary.VALUE);

        // Convert Integer to Byte Array
        HexString hsTlvValue =
            new HexString(DataTypeFormatConversion.inetAddressToByteArray(sTlvValue));

        // Add Byte Array TLV
        try {
          tbLocalTlvBuilder.add(iType, hsTlvValue.toByteArray());
        } catch (TlvException e) {
          e.printStackTrace();
        }

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary() -> DATA_TYPE_BYTE_ARRAY_IPV4_ADDR: "
                    + tbLocalTlvBuilder.toString());

      } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_BYTE_ARRAY_IPV6_ADDR)) {

        // Get String Value HEX String
        String sTlvValue = joTlvDictionary.getString(Dictionary.VALUE);

        // Convert Integer to Byte Array
        HexString hsTlvValue =
            new HexString(DataTypeFormatConversion.inetAddressToByteArray(sTlvValue));

        // Add Byte Array TLV
        try {
          tbLocalTlvBuilder.add(iType, hsTlvValue.toByteArray());
        } catch (TlvException e) {
          e.printStackTrace();
        }

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary() -> DATA_TYPE_BYTE_ARRAY_IPV6_ADDR: "
                    + tbLocalTlvBuilder.toString());

      } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_TRANSPORT_ADDR_IPV4_ADDR)) {

        // Get String Value HEX String
        String sTlvValue = joTlvDictionary.getString(Dictionary.VALUE);

        // Convert Integer to Byte Array
        HexString hsTlvValue =
            new HexString(DataTypeFormatConversion.ipv4TransportAddressToByteArray(sTlvValue));

        // Add Byte Array TLV
        try {
          tbLocalTlvBuilder.add(iType, hsTlvValue.toByteArray());
        } catch (TlvException e) {
          e.printStackTrace();
        }

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary() -> DATA_TYPE_TRANSPORT_ADDR_IPV4_ADDR: "
                    + tbLocalTlvBuilder.toString());

      } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_TRANSPORT_ADDR_IPV6_ADDR)) {

        // Get String Value HEX String
        String sTlvValue = joTlvDictionary.getString(Dictionary.VALUE);

        // Convert Integer to Byte Array
        HexString hsTlvValue =
            new HexString(DataTypeFormatConversion.ipv6TransportAddressToByteArray(sTlvValue));

        // Add Byte Array TLV
        try {
          tbLocalTlvBuilder.add(iType, hsTlvValue.toByteArray());
        } catch (TlvException e) {
          e.printStackTrace();
        }

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary() -> DATA_TYPE_TRANSPORT_ADDR_IPV6_ADDR: "
                    + tbLocalTlvBuilder.toString());

      } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_TRANSPORT_ADDR_INET_ADDR)) {

        // Get String Value HEX String
        String sTlvValue = joTlvDictionary.getString(Dictionary.VALUE);

        // Convert Integer to Byte Array
        HexString hsTlvValue =
            new HexString(DataTypeFormatConversion.inetTransportAddressToByteArray(sTlvValue));

        // Add Byte Array TLV
        try {
          tbLocalTlvBuilder.add(iType, hsTlvValue.toByteArray());
        } catch (TlvException e) {
          e.printStackTrace();
        }

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary() -> DATA_TYPE_TRANSPORT_ADDR_INET_ADDR: "
                    + tbLocalTlvBuilder.toString());

      } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_MAC_ADDRESS)) {

        // Get String Value HEX String
        String sTlvValue = joTlvDictionary.getString(Dictionary.VALUE);

        // Convert Integer to Byte Array
        HexString hsTlvValue =
            new HexString(DataTypeFormatConversion.macAddressFormatToByteArray(sTlvValue));

        // Add Byte Array TLV
        try {
          tbLocalTlvBuilder.add(iType, hsTlvValue.toByteArray());
        } catch (TlvException e) {
          e.printStackTrace();
        }

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary() -> DATA_TYPE_MAC_ADDRESS: "
                    + tbLocalTlvBuilder.toString());

      } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_BYTE)) {

        // Get String Value HEX String
        String sTlvValue = joTlvDictionary.getString(Dictionary.VALUE);

        // Convert Integer to Byte Array
        HexString hsTlvValue = new HexString(DataTypeFormatConversion.hexStringToByte(sTlvValue));

        // Add Byte Array TLV
        try {
          tbLocalTlvBuilder.add(iType, hsTlvValue.toByteArray());
        } catch (TlvException e) {
          e.printStackTrace();
        }

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary() -> DATA_TYPE_BYTE: "
                    + tbLocalTlvBuilder.toString());

      } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_OID_ASN1_OBJECT_6)) {

        // Get String Value HEX String
        String sTlvValue = joTlvDictionary.getString(Dictionary.VALUE);

        // Convert OID to Byte Array
        HexString hsOIDObj6 = new HexString(DataTypeFormatConversion.oidObj6ToByteArray(sTlvValue));

        // Add Byte Array TLV
        try {
          tbLocalTlvBuilder.add(iType, hsOIDObj6.toByteArray());
        } catch (TlvException e) {
          e.printStackTrace();
        }

        logger.debug(
            () ->
                "TlvAssembler.buildTlvFromTlvDictionary() -> DATA_TYPE_OID_ASN1_OBJECT_6: "
                    + tbLocalTlvBuilder.toString());
      }
    }

    return tbLocalTlvBuilder;
  }
}
