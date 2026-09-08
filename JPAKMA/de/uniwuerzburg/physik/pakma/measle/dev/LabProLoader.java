//
//  LabProLoader.java
//  jpakma
//
//  Created by Stefan Schoenberger on Fri Feb 14 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.measle.dev;

import java.util.*;
import com.fazecast.jSerialComm.*;


/**
 * Der LabProLoader ist - wie der Name vermuten l��t - daf�r zust�ndig,
 * Ger�te vom Typ Vernier LabPro an den seriellen Schnittstellen zu finden
 * und zu initialisieren.
 *
 * Dreh- und Angelpunkt ist die Methode open(), die entweder alle verf�gbaren
 * Ports nach einem Ger�t scannt oder das LabPro an einem definierten Port zu
 * finden versucht.
 *
 * In jedem Fall liefert der LabProLoader maximal ein LabProDev-Objekt zur�ck,
 * sind mehr als ein LabPro-Ger�t angeschlossen, wird die Suche abgebrochen,
 * sobald das erste Ger�t gefunden wurde.
 *
 * @see LabProDev
 **/
public class LabProLoader {
    public final static String MODEL_LABPRO = "measle:labpro";
    private static LabProLoader instance = null;


    public static LabProLoader getInstance() {
        if ( instance==null )
            instance = new LabProLoader();
        return instance;
    }

    // ---- Model-I/O ----

    public static String getChannelKey( int idx ) {
        if ( idx>=0 && idx<6 )
            return "dev#"+idx+".chan";
        else
            return null;
    }
    

    public static String getModeKey( int idx ) {
        if ( idx>=0 && idx<6 )
            return "dev#"+idx+".mode";
        else
            return null;
    }
    
    // ---- Loader ----
    
    private LabProDev labProDev = null;
    private SerialPort comPort = null;

    /**
     * @param port Portname, so wie er von <code>getAllPortNames()</code>
     *             geliefert wird oder <code>null</code>. Mit Argument
     *             <code>null</code> wird an allen Schnittstellen nach
     *             einem Ger�t gesucht und dieses - sofern eines gefunden
     *             wurde - zur�ckgegeben.
     * @return ein <code>LabProDev</code>-Objekt oder <code>null</code>, falls
     *         kein Ger�t gefunden werden konnte.
     **/
    public LabProDev open( String port ) {
        SerialPort[] portList = SerialPort.getCommPorts();

        close();

        for ( int i = 0; i < portList.length; i++ ) {
            SerialPort serialPort = portList[i];
            System.out.println( "Port: " + serialPort.getSystemPortName() );
            if ( port!=null && !serialPort.getSystemPortName().equals( port ) )
                continue;
            
            if ( serialPort.openPort() ) {
                labProDev = checkPortForDevice( serialPort );
                if ( labProDev!=null ) {
                    comPort = serialPort;
                    break;
                } else
                    serialPort.closePort();
            } else {
                System.err.println( "Port " + serialPort.getSystemPortName() + " already in use or cannot be opened." );
            }
        }

        return labProDev;
    }
    
    protected void finalize() throws Throwable {
        close();
    }

    /**
     * Liefert das LabPro-Ger�t zur�ck oder <code>null</code>, wenn
     * keines zuvor mit <code>open()</code> ge�ffnet wurde.
     **/
    public LabProDev getDevice() {
        return labProDev;
    }
    
    /**
     * Die Methode <code>close()</code> ist unbedingt symmetrisch zu
     * <code>open()</code> aufzurufen, da nur dann die ge�ffnete Schnitstelle
     * wieder geschlossen wird.
     **/
    public void close() {
        if ( labProDev!=null ) {
            SerialPort port = labProDev.getSerialPort();
            labProDev.close();
            port.closePort();
            comPort = null;
            labProDev = null;
        }
    }

    /**
     * Liefert den Namen der Schnittstelle, an der beim letzten
     * <code>open()</code>-Auffruf ein LabPro-Ger�t gefunden wurde oder
     * <code>null</code>, falls keines gefunden worden war.
     *
     * @return Schnittstellenbezeichner oder <code>null</code>
     **/
    public String getPortName() {
        return comPort!=null?comPort.getSystemPortName():null;
    }

    /**
     * Diese Methode liefert einen Vektor mit allen in Frage kommenden
     * Schnittstellen, an der nach einem LabPro-Ger�t gesucht werden kann.
     *
     * @return Vektor mit allen Schnittstellennamen
     **/
    public Vector getAllPortNames() {
        Vector v = new Vector();
        try {
            SerialPort[] portList = SerialPort.getCommPorts();
            for (int i=0; i<portList.length; i++) {
                v.add( portList[i].getSystemPortName() );
            }
        } catch ( Exception e ) {
            System.err.println( "LabPro: error while looking for available serial ports" );           
        }
        return v;
    }
    
    protected LabProDev checkPortForDevice( SerialPort port ) {
        try {
            port.setComPortParameters( 38400,
                                      8,
                                      SerialPort.ONE_STOP_BIT,
                                      SerialPort.NO_PARITY );
        } catch ( Exception e ) {
            System.err.println( "LabPro: could not establish LabPro serial port settings on port "+port );
            return null;
        }
        LabProDev lpd = null;
        try {
            lpd = new LabProDev( port );
            if ( lpd.initialize() )
                return lpd;
            lpd.close();
        } catch ( Exception e ) {
            System.err.println( "LabPro: could not detect LabPro device on port "+port );           
            return null;
        }
        return null;
    }
}
