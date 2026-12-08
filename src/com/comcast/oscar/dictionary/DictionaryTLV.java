/*
 * Copyright 2015 - 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.dictionary;

import com.comcast.oscar.ber.OIDToJSONArray;
import com.comcast.oscar.datatype.DataTypeDictionaryReference;
import com.comcast.oscar.parser.tlvParser;
import com.comcast.oscar.utilities.HexString;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

public class DictionaryTLV implements Dictionary {

  private static final Logger logger = LogManager.getLogger(DictionaryTLV.class);

  /**
   * Select Static DOCSIS or PACKET_CABLE
   *
   * @param iDictionaryTlvType
   */
  DictionaryTLV(int iDictionaryTlvType) {
    // Load Dictionary
  }

  /**
   * @param iType Integer
   * @see com.comcast.oscar.dictionary.Dictionary#getMajorTlvDefinition(Integer)
   */
  public void getMajorTlvDefinition(Integer iType) {}

  /**
   * @param iType Integer
   * @return JSONObject
   * @see com.comcast.oscar.dictionary.Dictionary#getTlvDefinition(Integer)
   */
  public JSONObject getTlvDefinition(Integer iType) {
    return null;
  }

  /**
   * @param iCableLabsConfigType int
   * @return JSONArray
   * @see com.comcast.oscar.dictionary.Dictionary#getAllTlvDefinition(int)
   */
  public JSONArray getAllTlvDefinition(int iCableLabsConfigType) {
    return null;
  }

  /**
   * @param sTlvDotNotation Example 24.1.3
   * @param dsq TlvDictionary
   * @return ArrayDeque<String> of TLV Names found in Dictionary
   */
  public static ArrayDeque<String> getTypeHierarchyStack(
      String sTlvDotNotation, TlvDictionary dsq) {
    return getTypeHierarchyStack(
        sTlvDotNotation, dsq.getTlvDefinition(Integer.decode(sTlvDotNotation.split("\\.")[0])));
  }

  private static ArrayDeque<String> getTypeHierarchyStack(
      String sTlvDotNotation, JSONObject joTlvDictionary) {

    ArrayDeque<String> adTypeHierarchyStack = new ArrayDeque<String>();

    List<String> lsTlvDotNotation = new ArrayList<String>();

    lsTlvDotNotation = Arrays.asList(sTlvDotNotation.split("\\."));

    logger.debug("ConfigrationFileExport.getTlvDefintion(): {}", lsTlvDotNotation);

    // Search for TLV Definition
    if (lsTlvDotNotation.size() == 1) {

      try {
        adTypeHierarchyStack.addFirst(joTlvDictionary.getString(Dictionary.TLV_NAME));
      } catch (JSONException e) {
        e.printStackTrace();
      }

    } else if (lsTlvDotNotation.size() >= 1) {

      try {
        adTypeHierarchyStack.addFirst(joTlvDictionary.getString(Dictionary.TLV_NAME));
      } catch (JSONException e) {
        e.printStackTrace();
      }

      int iRecursiveSearch = 0;

      while (iRecursiveSearch < lsTlvDotNotation.size()) {

        logger.debug("ConfigrationFileExport.getTlvDefintion(): WHILE-LOOP");

        try {

          if (joTlvDictionary
              .getString(Dictionary.TYPE)
              .equals(lsTlvDotNotation.get(iRecursiveSearch))) {

            if (joTlvDictionary.getBoolean(Dictionary.ARE_SUBTYPES)) {

              try {
                JSONArray jaTlvDictionary = joTlvDictionary.getJSONArray(Dictionary.SUBTYPE_ARRAY);

                for (int iIndex = 0; iIndex < jaTlvDictionary.length(); iIndex++) {

                  logger.debug("ConfigrationFileExport.getTlvDefintion(): FOR-LOOP");

                  JSONObject joTlvDictionaryTemp = jaTlvDictionary.getJSONObject(iIndex);

                  if (joTlvDictionaryTemp
                      .getString(Dictionary.TYPE)
                      .equals(lsTlvDotNotation.get(iRecursiveSearch + 1))) {
                    joTlvDictionary = joTlvDictionaryTemp;
                    iRecursiveSearch++;

                    try {
                      adTypeHierarchyStack.addFirst(joTlvDictionary.getString(Dictionary.TLV_NAME));
                    } catch (JSONException e) {
                      e.printStackTrace();
                    }

                    break;
                  }
                }

              } catch (JSONException e) {
                e.printStackTrace();
              }

            } else {

              iRecursiveSearch++;
            }
          }

        } catch (JSONException e1) {
          e1.printStackTrace();
        }
      }
    }

    return adTypeHierarchyStack;
  }

  /**
   * @param joDictionary
   * @param iValue
   */
  public static void updateDictionaryValue(JSONObject joDictionary, int iValue) {
    try {
      joDictionary.put(Dictionary.VALUE, iValue);
    } catch (JSONException e) {
      e.printStackTrace();
    }
  }

  /**
   * @param joDictionary
   * @param sValue
   */
  public static void updateDictionaryValue(JSONObject joDictionary, String sValue) {
    try {
      joDictionary.put(Dictionary.VALUE, sValue);
    } catch (JSONException e) {
      e.printStackTrace();
    }
  }

  /**
   * @param joDictionary
   * @param boolValue boolean
   */
  public static void updateDictionaryValue(JSONObject joDictionary, boolean boolValue) {
    try {
      joDictionary.put(Dictionary.VALUE, boolValue);
    } catch (JSONException e) {
      e.printStackTrace();
    }
  }

  /**
   * @param jaDictionary
   * @return Map<String,Integer>
   */
  public static Map<String, Integer> getTopLevelTypeNameToTypeViaDictionary(
      JSONArray jaDictionary) {

    Map<String, Integer> msiTypeNameToType = new HashMap<String, Integer>();

    logger.debug(
        "DictionaryTLV.getAllTopLevelTypeNameToTypeViaDictionary(): JA-DICT: -> {}", jaDictionary);

    for (int iJsonArrayIndex = 0; iJsonArrayIndex < jaDictionary.length(); iJsonArrayIndex++) {

      // Get Object
      JSONObject joTlvDictionary = new JSONObject();
      try {
        joTlvDictionary = jaDictionary.getJSONObject(iJsonArrayIndex);
      } catch (JSONException e) {
        e.printStackTrace();
      }

      try {
        msiTypeNameToType.put(
            joTlvDictionary.getString(Dictionary.TLV_NAME),
            joTlvDictionary.getInt(Dictionary.TYPE));
      } catch (JSONException e) {
        e.printStackTrace();
      }
    }

    logger.debug(
        () ->
            "DictionaryTLV.getAllTopLevelTypeNameToTypeViaDictionary(): Map ->  "
                + msiTypeNameToType.toString());

    return msiTypeNameToType;
  }

  /**
   * @param adqsTypeHierarchyStack - TLV Name
   * @param joDictionary
   * @param sValue
   */
  public static void updateDictionaryValue(
      final ArrayDeque<String> adqsTypeHierarchyStack,
      JSONObject joDictionary,
      final String sValue) {

    // Create a local copy
    ArrayDeque<String> adqsTypeHierarchyStackLocal = adqsTypeHierarchyStack.clone();

    logger.debug(
        "DictionaryTLV.updateDictionaryValue(ad,jo,s): adqsTypeHierarchyStackLocal: {}",
        adqsTypeHierarchyStackLocal);
    logger.debug("DictionaryTLV.updateDictionaryValue(ad,jo,s): sValue: {}", sValue);

    try {

      if (joDictionary.get(Dictionary.DATA_TYPE) == DataTypeDictionaryReference.DATA_TYPE_OID) {

        logger.debug("DictionaryTLV.updateDictionaryValue(ad,jo,s): DATA_TYPE_OID: {}", sValue);

      } else if (joDictionary.getBoolean(Dictionary.ARE_SUBTYPES)) {

        // Remove Starting TlvName
        adqsTypeHierarchyStackLocal.removeLast();

        searchAndUpdateDictionaryValue(
            adqsTypeHierarchyStackLocal,
            joDictionary.getJSONArray(Dictionary.SUBTYPE_ARRAY),
            sValue);
      } else {
        searchAndUpdateDictionaryValue(adqsTypeHierarchyStackLocal, joDictionary, sValue);
      }

    } catch (JSONException e) {
      e.printStackTrace();
    }
  }

  /**
   * @param adqsTypeHierarchyStack
   * @param joDictionary
   * @param ctx
   * @return JSONObject
   */
  public static JSONObject updateDictionaryValue(
      final ArrayDeque<String> adqsTypeHierarchyStack,
      JSONObject joDictionary,
      tlvParser.SnmpContext ctx) {

    // Create a local copy
    ArrayDeque<String> adqsTypeHierarchyStackLocal = adqsTypeHierarchyStack.clone();

    logger.debug(
        "DictionaryTLV.updateDictionaryValue(ad,jo,ctx): adqsTypeHierarchyStackLocal: {}",
        adqsTypeHierarchyStackLocal);
    logger.debug(
        () -> "DictionaryTLV.updateDictionaryValue(ad,jo,ctx): OID ------> " + ctx.oid().getText());
    logger.debug(
        () ->
            "DictionaryTLV.updateDictionaryValue(ad,jo,ctx): DATA-TYPE-> "
                + ctx.dataType().getText());
    logger.debug(
        () ->
            "DictionaryTLV.updateDictionaryValue(ad,jo,ctx): VALUE-----> " + ctx.value().getText());

    try {

      joDictionary.put(Dictionary.VALUE, new OIDToJSONArray(ctx).toJSONArray());

    } catch (JSONException e) {
      e.printStackTrace();
    }

    logger.debug("DictionaryTLV.updateDictionaryValue(ad,jo,s){}", joDictionary);

    return joDictionary;
  }

  /**
   * @param adqsTypeHierarchyStack
   * @param sValue
   * @param jaTlvDictionary JSONArray
   */
  private static void searchAndUpdateDictionaryValue(
      ArrayDeque<String> adqsTypeHierarchyStack, JSONArray jaTlvDictionary, final String sValue) {

    // Create a local copy
    ArrayDeque<String> adqsTypeHierarchyStackLocal = adqsTypeHierarchyStack.clone();

    // Cycle thru JSON Array and inspect each JSON Object
    for (int iJsonArrayIndex = 0; iJsonArrayIndex < jaTlvDictionary.length(); iJsonArrayIndex++) {

      logger.debug(
          "DictionaryTLV.searchAndUpdateDictionaryValue(ad,ja,s) +-----INDEX: {}-----+",
          iJsonArrayIndex);

      JSONObject joTlvDictionary = null;

      try {
        joTlvDictionary = jaTlvDictionary.getJSONObject(iJsonArrayIndex);
      } catch (JSONException e1) {
        e1.printStackTrace();
      }

      try {

        // Check to see if this object have SubTypes , if so go into SubType Array
        if ((joTlvDictionary.getBoolean(Dictionary.ARE_SUBTYPES))
            && (joTlvDictionary
                .getString(Dictionary.TLV_NAME)
                .equalsIgnoreCase(adqsTypeHierarchyStackLocal.peekLast()))) {

          logger.debug(
              "DictionaryTLV.searchAndUpdateDictionaryValue(ad,ja,s) SUB-TYPE-ARRAY-TRUE: {}",
              joTlvDictionary);
          logger.debug(
              () ->
                  "DictionaryTLV.searchAndUpdateDictionaryValue(ad,ja,s) -> TLV-SUB-NAME: -> "
                      + adqsTypeHierarchyStackLocal.peekLast());

          adqsTypeHierarchyStackLocal.removeLast();

          searchAndUpdateDictionaryValue(
              adqsTypeHierarchyStackLocal,
              joTlvDictionary.getJSONArray(Dictionary.SUBTYPE_ARRAY),
              sValue);

        } else if (adqsTypeHierarchyStackLocal.size() == 1) {

          logger.debug(
              "DictionaryTLV.searchAndUpdateDictionaryValue(ad,ja,s) SUB-TYPE-ARRAY-FALSE: {}",
              joTlvDictionary);

          searchAndUpdateDictionaryValue(adqsTypeHierarchyStackLocal, joTlvDictionary, sValue);
        }

      } catch (JSONException e) {
        e.printStackTrace();
      }
    }
  }

  /**
   * @param adqsTypeHierarchyStack
   * @param sValue
   * @param joTlvDictionary JSONObject
   * @return JSONObject
   */
  private static JSONObject searchAndUpdateDictionaryValue(
      ArrayDeque<String> adqsTypeHierarchyStack, JSONObject joTlvDictionary, final String sValue) {

    logger.debug(
        () ->
            "DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s): Peek: "
                + adqsTypeHierarchyStack.peek());

    try {
      if (joTlvDictionary
          .getString(Dictionary.TLV_NAME)
          .equalsIgnoreCase(adqsTypeHierarchyStack.peek())) {

        String sDataType = joTlvDictionary.getString(Dictionary.DATA_TYPE);

        // Determine Data Type and insert with correct
        // Convert Value to Proper Data Type
        if (sDataType.equals("unsigned_integer")) {
          java.math.BigInteger value = new java.math.BigInteger(sValue);
          int width = joTlvDictionary.getInt(Dictionary.LENGTH_MIN);
          if (value.signum() < 0 || value.bitLength() > width * 8) {
            throw new IllegalArgumentException("Unsigned TLV value exceeds " + width + " octets");
          }
          joTlvDictionary.put(Dictionary.VALUE, value);
        } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_INTEGER)) {

          logger.debug("DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s): {}", sValue);

          if (joTlvDictionary.has("displayFormat")) {
            joTlvDictionary.put(
                Dictionary.VALUE,
                com.comcast.oscar.datatype.NumericTlvValue.integer(sValue, joTlvDictionary));
          } else if (sValue.startsWith("[") || sValue.contains(":")) {
            byte[] bytes = HexString.parseHex(sValue);
            if (bytes.length != joTlvDictionary.getInt(Dictionary.LENGTH_MAX)) {
              throw new IllegalArgumentException(
                  com.comcast.oscar.datatype.NumericTlvValue.context(joTlvDictionary)
                      + ": incorrect integer payload width");
            }
            joTlvDictionary.put(Dictionary.VALUE, new HexString(bytes).toInteger());
          } else {
            joTlvDictionary.put(Dictionary.VALUE, Integer.parseInt(sValue));
          }

        } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_OID)) {
          /* DO NOTHING */
        } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_BYTE_ARRAY)) {

          logger.debug(
              "DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s) -> DATA_TYPE_BYTE_ARRAY: {}",
              sValue);

          // Insert Value into JSON Object
          joTlvDictionary.put(Dictionary.VALUE, sValue);

        } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_STRING_NULL_TERMINATED)) {

          logger.debug(
              "DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s) ->"
                  + " DATA_TYPE_STRING_NULL_TERMINATED: {}",
              sValue);

          // Insert Value into JSON Object
          joTlvDictionary.put(Dictionary.VALUE, sValue);

        } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_STRING)) {

          logger.debug(
              "DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s) -> DATA_TYPE_STRING: {}",
              sValue);

          // Insert Value into JSON Object
          joTlvDictionary.put(Dictionary.VALUE, sValue);

        } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_MULTI_TLV_BYTE_ARRAY)) {

          logger.debug(
              "DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s) ->"
                  + " DATA_TYPE_MULTI_TLV_BYTE_ARRAY: {}",
              sValue);

          // Insert Value into JSON Object
          joTlvDictionary.put(Dictionary.VALUE, sValue);

        } else if (sDataType.equals(
            DataTypeDictionaryReference.DATA_TYPE_TRANSPORT_ADDR_IPV4_ADDR)) {

          logger.debug(
              "DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s) ->"
                  + " DATA_TYPE_TRANSPORT_ADDR_IPV4_ADDR: {}",
              sValue);

          // Insert Value into JSON Object
          joTlvDictionary.put(Dictionary.VALUE, sValue);

        } else if (sDataType.equals(
            DataTypeDictionaryReference.DATA_TYPE_TRANSPORT_ADDR_IPV6_ADDR)) {

          logger.debug(
              "DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s) ->"
                  + " DATA_TYPE_TRANSPORT_ADDR_IPV6_ADDR: {}",
              sValue);

          // Insert Value into JSON Object
          joTlvDictionary.put(Dictionary.VALUE, sValue);

        } else if (sDataType.equals(
            DataTypeDictionaryReference.DATA_TYPE_TRANSPORT_ADDR_INET_ADDR)) {

          logger.debug(
              "DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s) ->"
                  + " DATA_TYPE_TRANSPORT_ADDR_INET_ADDR: {}",
              sValue);

          // Insert Value into JSON Object
          joTlvDictionary.put(Dictionary.VALUE, sValue);

        } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_DOUBLE_BYTE_ARRAY)) {

          logger.debug(
              "DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s) ->"
                  + " DATA_TYPE_DOUBLE_BYTE_ARRAY: {}",
              sValue);

          // Insert Value into JSON Object
          joTlvDictionary.put(Dictionary.VALUE, sValue);

        } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_STRING_BITS)) {

          logger.debug(
              "DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s) -> DATA_TYPE_STRING_BITS: {}",
              sValue);

          // Insert Value into JSON Object
          joTlvDictionary.put(Dictionary.VALUE, sValue);

        } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_MAC_ADDRESS)) {

          logger.debug(
              "DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s) -> DATA_TYPE_MAC_ADDRESS: {}",
              sValue);

          // Insert Value into JSON Object
          joTlvDictionary.put(Dictionary.VALUE, sValue);

        } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_BYTE_ARRAY_IPV4_ADDR)
            || sDataType.equals("byte_array_inet_address")) {

          logger.debug(
              "DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s) ->"
                  + " DATA_TYPE_BYTE_ARRAY_IPV4_ADDR: {}",
              sValue);

          // Insert Value into JSON Object
          joTlvDictionary.put(Dictionary.VALUE, sValue);

        } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_BYTE_ARRAY_IPV6_ADDR)) {

          logger.debug(
              "DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s) ->"
                  + " DATA_TYPE_BYTE_ARRAY_IPV6_ADDR: {}",
              sValue);

          // Insert Value into JSON Object
          joTlvDictionary.put(Dictionary.VALUE, sValue);

        } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_BYTE)) {

          logger.debug(
              "DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s) -> DATA_TYPE_BYTE: {}",
              sValue);

          // Insert Value into JSON Object
          joTlvDictionary.put(Dictionary.VALUE, sValue);

        } else if (sDataType.equals(DataTypeDictionaryReference.DATA_TYPE_OID_ASN1_OBJECT_6)) {

          logger.debug(
              "DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s) -> DATA_TYPE_BYTE: {}",
              sValue);

          // Insert Value into JSON Object
          joTlvDictionary.put(Dictionary.VALUE, sValue);
        }
      }

    } catch (JSONException e) {
      e.printStackTrace();
    }

    logger.debug(
        "DictionaryTLV.searchAndUpdateDictionaryValue(ad,jo,s): RETURN: {}", joTlvDictionary);

    return joTlvDictionary;
  }
}
