/*
 * Copyright 2015 - 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.netsnmp;

import com.comcast.oscar.utilities.DirectoryStructure;
import com.comcast.oscar.utilities.PrettyPrint;
import com.fasterxml.jackson.core.JsonGenerationException;
import com.fasterxml.jackson.core.JsonParseException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.JsonMappingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileNotFoundException;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.PrintWriter;
import java.net.URI;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.apache.commons.collections4.BidiMap;
import org.apache.commons.collections4.bidimap.DualHashBidiMap;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;

public class NetSNMP {

  private static final Logger logger = LogManager.getLogger(NetSNMP.class);

  private static ObjectMapper omNetSNMP = null;
  private static BidiMap<String, String> bmDotTextMap = null;

  private static final Pattern NETSNMP_DESCRIPTION =
      Pattern.compile("" + ".*DESCRIPTION\\s+\"(.*)\"", Pattern.CASE_INSENSITIVE);

  static {

    /*If no Mapping Exist, Create a new Mapping file */
    initializeCache(DirectoryStructureNetSNMP.fNetSNMPJSON());

    omNetSNMP = new ObjectMapper();

    bmDotTextMap = new DualHashBidiMap<String, String>();

    try {
      bmDotTextMap =
          omNetSNMP.readValue(
              DirectoryStructureNetSNMP.fNetSNMPJSON(),
              new TypeReference<DualHashBidiMap<String, String>>() {});
    } catch (JsonParseException e) {
      System.out.println(
          "Error in reading " + Constants.DOTTED_TEXTUAL_NetSNMP_MAP_FILE + ", Delete File");
    } catch (JsonMappingException e) {
      System.out.println(
          "Error in reading " + Constants.DOTTED_TEXTUAL_NetSNMP_MAP_FILE + ", Delete File");
    } catch (IOException e) {
      System.out.println(
          "Error in reading " + Constants.DOTTED_TEXTUAL_NetSNMP_MAP_FILE + ", Delete File");
    }
  }

  /**
   * Convert: docsDevNmAccessIp.1 -> .1.3.6.1.2.1.69.1.2.1.2.1
   *
   * @param sOID OID either Dotted or Textual OID
   * @return .1.3.6.x.x.x.x.x
   */
  public static String toDottedOID(String sOID) {

    logger.debug("NetSNMP.toDottedOID(): {}", sOID);

    if (isDottedOID(sOID)) {

      logger.debug("NetSNMP.toDottedOID() Is a DootedOID -> {}", sOID);

      return sOID;
    }

    /* If there is an entry, get OID Lookup*/
    if (!CheckOIDDBLookup(sOID).isEmpty()) {
      return CheckOIDDBLookup(sOID);
    }

    /* If not installed, bypass and return input */
    if (!isSnmptranslateInstalled()) {
      return sOID;
    }

    String sDottedOID = "";

    /* Not a clean way to do it, but it works */
    String sSnmpTranslate =
        Constants.SNMP_TRANSLATE_CMD
            + Constants.MIB_PARAMETER
            + Constants.SNMP_TRANSLATE_OID_NAME_2_OID_DEC
            + sOID.replaceAll("\\s+1", " .iso").replaceAll("\\s+\\.1", " .iso");

    logger.debug("NetSNMP.toDottedOID(): {}", sSnmpTranslate);

    /* Get the String Return */
    sDottedOID = runSnmpTranslate(sSnmpTranslate).get(0);

    /* Add Converted OIDS to Map for later Storage */
    UpdateJsonDB(sOID, sDottedOID);

    logger.debug("NetSNMP.toDottedOID(): {}", sDottedOID);

    return runSnmpTranslate(sSnmpTranslate).get(0);
  }

  /**
   * Convert: .1.3.6.1.2.1.69.1.2.1.2.1 -> docsDevNmAccessIp.1
   *
   * @param sOID OID either Dotted or Textual OID
   * @return Example: docsDevNmAccessIp.1
   */
  public static String toTextualOID(String sOID) {

    logger.debug("NetSNMP.toTextualOID(): {}", sOID);

    if (!isDottedOID(sOID)) {
      return sOID;
    }

    if (!CheckOIDDBLookup(sOID).isEmpty()) {

      logger.debug(() -> "NetSNMP.toTextualOID(): (" + CheckOIDDBLookup(sOID) + ")");

      return CheckOIDDBLookup(sOID);
    }

    /* If not installed, bypass and return input */
    if (!isSnmptranslateInstalled()) {
      return sOID;
    }

    String sTextualOID = "";

    String sSnmpTranslate =
        Constants.SNMP_TRANSLATE_CMD
            + Constants.MIB_PARAMETER
            + Constants.SNMP_TRANSLATE_OID_DEC_2_OID_NAME
            + sOID;

    logger.debug("NetSNMP.toTextualOID(): {}", sSnmpTranslate);

    sTextualOID = runSnmpTranslate(sSnmpTranslate).get(0);

    /* Add Converted OIDS to Map for later Storage */
    UpdateJsonDB(sOID, sTextualOID);

    logger.debug("NetSNMP.toTextualOID(): {}", sTextualOID);

    return sTextualOID;
  }

  /**
   * @param sOID OID either Dotted or Textual OID
   * @param boolDotTextFormat TRUE = Textual OID Output , FALSE = Dotted OID Output
   * @return Dotted or Textual OID
   */
  public static String toOIDFormat(String sOID, boolean boolDotTextFormat) {

    /* Textual OID */
    if (boolDotTextFormat) {
      return toTextualOID(sOID);
    }
    /* Dotted OID */
    else {
      return toDottedOID(sOID);
    }
  }

  /**
   * Detects the optional host OID translation tool for ordinary Java consumers.
   *
   * @return true when snmptranslate is available; false in embedded Python mode, which uses numeric
   *     OIDs and bundled aliases without host processes No process is started when
   *     oscar.python.embedded is true. CLI defaults remain unchanged.
   */
  public static boolean isSnmptranslateInstalled() {

    if (Boolean.getBoolean("oscar.python.embedded")) {
      return false;
    }

    String sSnmpTranslate = Constants.SNMP_TRANSLATE_CMD + Constants.SNMP_TRANSLATE_VERSION;

    if (runSnmpTranslate(sSnmpTranslate) == null) {
      return false;
    } else {
      return true;
    }
  }

  /**
   * If OID starts with .1.3.6 it is considered a DottedOID
   *
   * @param sOID .1.3.6.1.2.1.69.1.2.1.2.1 OR docsDevNmAccessIp.1
   * @return True if Dotted, False is not Dotted
   */
  public static boolean isDottedOID(String sOID) {

    if (Constants.ISO_ORG_DOD_DOTTED.matcher(sOID).find()) {
      return true;
    }

    return false;
  }

  /**
   * @param sOID .1.3.6.1.2.1.69.1.2.1.2.1 OR docsDevNmAccessIp.1
   * @return Description of OID
   */
  public static String getDescription(String sOID) {

    String sDescription = "";
    String sSnmpTranslate = "";

    logger.debug("NetSNMP.getDescription(): {}", sOID);

    /* If not installed, bypass and return input */
    if (!isSnmptranslateInstalled()) {
      return sOID;
    }

    /* If Dotted, Get Textual OID*/
    if (isDottedOID(sOID)) {

      sSnmpTranslate =
          Constants.SNMP_TRANSLATE_CMD
              + Constants.MIB_PARAMETER
              + Constants.SNMP_TRANSLATE_DESCRIPTION_DOTTED_OID
              + sOID;
    }
    /* If Textual, Get Dotted OID */
    else {
      sSnmpTranslate =
          Constants.SNMP_TRANSLATE_CMD
              + Constants.MIB_PARAMETER
              + Constants.SNMP_TRANSLATE_DESCRIPTION_TEXTUAL_OID
              + sOID;
    }

    logger.debug("NetSNMP.getDescription() TRANSLATE-CLI: {}", sSnmpTranslate);

    Matcher mDescription = NETSNMP_DESCRIPTION.matcher(runSnmpTranslate(sSnmpTranslate).toString());

    if (mDescription.find()) {
      sDescription =
          "\n" + PrettyPrint.ToParagraphForm(mDescription.group(1).replaceAll("\\s+", " "));
    }

    logger.debug("NetSNMP.getDescription() TRANSLATE-DESCRIPTION: {}", sDescription);

    if (sDescription.isEmpty()) {
      sDescription = "\nVerify that MIBS are loaded for OID: " + sOID;
    }

    return sDescription;
  }

  /** Clear DottedTextualNetSNMPMap.json and start new */
  public static void clearJsonDB() {

    if (DirectoryStructureNetSNMP.fNetSNMPJSON().exists()) {

      PrintWriter pw = null;
      try {
        pw = new PrintWriter(DirectoryStructureNetSNMP.fNetSNMPJSON());
      } catch (FileNotFoundException e) {
        e.printStackTrace();
      }
      pw.print("");
      pw.close();
    }

    initializeCache(DirectoryStructureNetSNMP.fNetSNMPJSON());
  }

  /**
   * @param sSnmpTranslateCMD
   * @return OID Translation - Null is snmptranslate is not installed
   */
  private static ArrayList<String> runSnmpTranslate(String sSnmpTranslateCMD) {

    logger.debug(sSnmpTranslateCMD);

    ArrayList<String> als = new ArrayList<String>();

    Process p = null;
    try {
      p = Runtime.getRuntime().exec(sSnmpTranslateCMD);
    } catch (IOException e1) {
      /* If not found or installed */
      return null;
    }

    BufferedReader stdInput = new BufferedReader(new InputStreamReader(p.getInputStream()));

    BufferedReader stdError = new BufferedReader(new InputStreamReader(p.getErrorStream()));

    String sStd_IO = "";

    /*Read the output from the command If Any */

    int iCounter = 0;
    try {
      while ((sStd_IO = stdInput.readLine()) != null) {

        // Clean up White Space
        if (!sStd_IO.isEmpty()) als.add(sStd_IO);

        if (logger.isDebugEnabled()) logger.debug(++iCounter + " IN: " + sStd_IO);
      }
    } catch (IOException e) {
      e.printStackTrace();
    }

    try {
      while ((sStd_IO = stdError.readLine()) != null) {

        als.add(sStd_IO);

        if (logger.isDebugEnabled()) logger.debug(++iCounter + " OUT: " + sStd_IO);
      }
    } catch (IOException e) {
      e.printStackTrace();
    }

    return als;
  }

  public static class DirectoryStructureNetSNMP extends DirectoryStructure {

    /**
     * Locate the mutable OID cache from a native path or an ASCII file URI startup property.
     *
     * <p>The oscar.snmp.cache.path override accepts a percent-encoded file URI so embedded JVM
     * startup options preserve Unicode paths across native code pages. Native paths retain their
     * existing meaning. No directory or cache is created by this lookup.
     *
     * @return cache file, normally res/DottedTextualNetSNMPMap.json
     * @throws IllegalArgumentException if a file URI is malformed, relative or contains a fragment
     */
    public static File fNetSNMPJSON() {
      String cachePath = System.getProperty("oscar.snmp.cache.path");
      if (cachePath != null && !cachePath.isBlank()) {
        if (cachePath.startsWith("file:")) {
          return new File(URI.create(cachePath));
        }
        return new File(cachePath);
      }
      return new File(fResourcesDir(), Constants.DOTTED_TEXTUAL_NetSNMP_MAP_FILE);
    }
  }

  /**
   * @param sOIDKey
   * @param sOIDConvert
   */
  private static void UpdateJsonDB(String sOIDKey, String sOIDConvert) {

    bmDotTextMap.put(sOIDKey, sOIDConvert);

    try {
      omNetSNMP
          .writerWithDefaultPrettyPrinter()
          .writeValue(
              DirectoryStructureNetSNMP.fNetSNMPJSON(), new java.util.TreeMap<>(bmDotTextMap));
    } catch (JsonGenerationException e) {
      e.printStackTrace();
    } catch (JsonMappingException e) {
      e.printStackTrace();
    } catch (IOException e) {
      e.printStackTrace();
    }
  }

  /**
   * @param sOID
   * @return returns a lookup value, blank if nothing is found
   */
  private static String CheckOIDDBLookup(String sOID) {

    String sReturn = "";

    if (bmDotTextMap.containsKey(sOID)) {

      logger.debug(
          () -> "CheckOIDDBLookup().containsKey " + sOID + " -> " + bmDotTextMap.get(sOID));

      return bmDotTextMap.get(sOID);

    } else if (bmDotTextMap.containsValue(sOID)) {

      logger.debug(
          () -> "CheckOIDDBLookup().containsValue " + sOID + " -> " + bmDotTextMap.getKey(sOID));

      return bmDotTextMap.getKey(sOID);
    }

    return sReturn;
  }

  /** Initialize a missing or empty cache from the bundled OID map. */
  static void initializeCache(File cache) {
    if (cache.isFile() && cache.length() > 0) {
      return;
    }
    try (InputStream bundled =
        NetSNMP.class.getResourceAsStream("/" + Constants.DOTTED_TEXTUAL_NetSNMP_MAP_FILE)) {
      if (bundled == null) {
        throw new IOException("Bundled SNMP OID map is missing");
      }
      Files.createDirectories(cache.toPath().getParent());
      Files.copy(bundled, cache.toPath(), StandardCopyOption.REPLACE_EXISTING);
    } catch (IOException error) {
      throw new IllegalStateException("Cannot initialize SNMP OID map: " + cache, error);
    }
  }
}
