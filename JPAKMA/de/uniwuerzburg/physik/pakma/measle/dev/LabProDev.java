//
//  LabProDev.java
//  jpakma
//
//  Created by Stefan Schoenberger on Fri Feb 14 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.measle.dev;

import java.util.*;
import com.fazecast.jSerialComm.*;
import de.uniwuerzburg.physik.pakma.model.NotificationCenter;

/**
 * High-level Ger�teansteuerung f�r das Me�ger�t LabPro von Vernier
 * (www.vernier.com).
 *
 * @see LabProIO
 **/

public class LabProDev {
    private final static boolean DEBUG = false;
    public final static String NOTIFY_DATA_RECEIVED = "labpro:datareceived";
    private LabProIO io = null;
    private SerialPort port = null;
    private LabProEventListener iolistener = null;
    private int timeout = 500;

    public LabProDev( SerialPort port ) {
        this.port = port;
        io = new LabProIO( port );
        io.addListener( iolistener = new LabProListener() );
        io.initialize();
    }

    /**
     * liefert das Schnittstellenobjekt zur�ck, mit der diese Instanz
     * verbunden ist
     **/
    public SerialPort getSerialPort() {
        return port;
    }

    /**
     * Hinzuf�gen eines LabProEventListener, der immer dann aufgerufen
     * wird, wenn Daten vom LabPro-Ger�t angekommen sind.
     **/
    public void addListener( LabProEventListener listener ) {
        io.addListener( listener );
    }

    /**
     * Entfernen eines LabProEventListener
     **/
    public void removeListener( LabProEventListener listener ) {
        io.removeListener( listener );
    }

    /**
     * Initialisierung und Erkennung eines LabPro-Ger�tes.
     *
     * @return boolean <code>true</code> wenn ein LabPro-Ger�t gefunden
     *         wurde und initialisiert werden konnte, <code>true</code>
     *         wenn bei der Initialisierung ein Fehler aufgetreten ist
     *         (was normalerweise bedeutet, da� kein LabPro-Ger�t an dieser
     *         Schnittstelle gefunden wurde).
     **/
    public boolean initialize() {
        String s;
        io.writelnData( "s" );
        sleep( 10 );
        sendCommand( "0" );
        sleep( 10 );
        sendCommand( "0" );
        setTimeout( 500 );
        clearBuffer();
        s = sendCommandAndWait( "7" );
        if ( DEBUG )
            System.out.println( "Answer to s{7}: "+s );
        if ( s==null ) {
            s = sendCommandAndWait( "7" );
            if ( DEBUG )
                System.out.println( "Answer to s{7}: "+s );
        }
        if ( s!=null && s.length()>0 && s.charAt( 0 )=='{' )
            return true;
        return false;
    }

    /**
     * Der Timeout wird normalerweise intern abh�ngig vom Timing festgelegt,
     * aber f�r den unwahrscheinlichen Fall, da� man das Timeout von au�en
     * ver�ndern m�chte, gibt es hierf�r diese Funktion. Die Timeoutzeit gibt
     * an, wie lange auf eine Antwort des Me�ger�tes gewartet wird.
     *
     * @param ms Timeout in Millisekunden
     **/
    public void setTimeout( int ms ) {
        if ( ms<10 )
            ms = 10;
        else if ( ms>20000 )
            ms = 20000;
        timeout = ms;
    }

    /**
     * liefert den aktuellen Timeout-Wert in Millisekunden zur�ck
     *
     * @return Timeoutwert in Millisekunden
     **/
    public int getTimeout() {
        return timeout;
    }
    
    /**
     * (De-)Aktivieren eines Kanales und Betriebsmodus festlegen
     * (siehe Vernier LabPro Technical Manual)
     *
     * @param channel Kanal (1-4 beziehen sich auf die 4 Analogeing�nge,
     *        ansonsten siehe LabPro Technical Manual)
     * @param mode Betriebsmodus (f�r die analogen Eing�nge gilt:
     *        2=Spannungsmessung, 3=Strommessung, 0=deaktiviert. Weitere
     *        Betriebsmodi findet man im Technical Manual)
     * @return <code>true</code> wenn die Kombination der Parameter in
     *        Ordnung war und das Kommando gesendet werden konnte.
     **/
    public boolean activateChannel( int channel, int mode ) {
        String cmd = null;
        
        if ( mode<0 || mode>31 )
            return false;
        
        switch ( channel ) {
            case 0:
            case 1:
            case 2:
            case 3:
            case 4:
                cmd = "1,"+channel+","+mode;
                break;
            case 11:
            case 12:
                cmd = "1,"+channel+","+mode;
                break;
            case 21:
            case 22:
                cmd = "1,"+channel+","+mode;
                break;
            case 31:
            case 32:
                cmd = "1,"+channel+","+mode;
                break;
            default:
                return false;
        }
        if ( cmd!=null )
            return sendCommand( cmd );
        else
            return false;
    }

    /**
     * Deaktiviert einen bestimmten Kanal des Vernier LabPro-Ger�tes (siehe
     * LabPro Technical Manual)
     *
     * @return <code>true</code> wenn das Kommando gesendet werden konnte.
     **/
    public boolean deactivateChannel( int channel ) {
        return activateChannel( channel, 0 );
    }

    /**
     * startet eine freilaufende Messung, in der alle <code>ms</code>
     * Millisekunden das LabPro-Ger�t automatisch eine Messung durchf�hrt
     * und die Me�werte zur�ckliefert.
     *
     * @param ms Abstand in �-Sekunden zwischen zwei Messungen. Laut LabPro
     *        Technical Manual betr�gt der geringste Abstand (bei serieller
     *        Schnittstelle) 2 Millisekunden, der gr��tm�gliche
     *        16 Sekunden. Es hat sich jedoch gezeigt, da� unterhalb von
     *        etwa 25 ms das Ger�t die Me�abst�nde willk�rlich verdoppelt.
     **/
    public boolean startRealtimeMeasurement( long microsecs ) {
        int timeout = (int)(microsecs/1000L);
        if ( timeout<1000 )
            timeout = timeout*4;
        else
            timeout = timeout+500;
        return startRealtimeMeasurement( microsecs, timeout );
    }

    /**
     * @param timeout Timeout in Millisekunden
     **/
    public boolean startRealtimeMeasurement( long microsecs, int timeout ) {
        if ( microsecs<20 || microsecs>16000000 )
            return false;
        if ( timeout<10 )
            timeout = 10;
        setTimeout( timeout );
        double time = microsecs/1.0e6;
        return sendCommand( "3,"+time+",-1" );
    }
    
    /**
     * startet eine freilaufende Messung, in der alle <code>ms</code>
     * Millisekunden das LabPro-Ger�t eine Messung durchf�hrt und in den
     * interne Speicher ablegt.
     *
     * @param ms Abstand in �-Sekunden zwischen zwei Messungen.
     * @param samples Anzahl durchzuf�hrender Messungen.     
     **/
    public boolean startMeasurement( long microsecs, int samples ) {
        int timeout = (int)(microsecs*samples*1500.0);
        return startMeasurement( microsecs, samples, timeout );
    }

    /**
     * @param timeout Timeout in Millisekunden.
     **/
    public boolean startMeasurement( long microsecs, int samples, int timeout ) {
        if ( samples<=0 )
            return false;
        if ( microsecs<20 || microsecs>16000000 )
            return false;
        if ( timeout<10 )
            timeout = 10;
        setTimeout( timeout );
        double time = microsecs/1.0e6;
        return sendCommand( "3,"+time+","+samples+",0" );
    }

    /**
     * Diese Methode sendet eine Anforderung an das LabPro-Ger�t, die
     * zuvor gemessenen Daten zu schicken. Auf eine Antwort wird nicht
     * gewartet.
     *
     * @return <code>true</code> wenn das Kommando zum Ger�t geschickt
     *         werden konnte.
     **/
    public boolean sendDataRequest() {
        return io.writelnData( "g" );
    }
    
    /**
     * R�cksetzen des Ger�tes. Alle Einstellungen werden auf die Defaultwerte
     * zur�ckgesetzt, laufende Messungen abgebrochen.
     **/
    public void reset() {
        io.writelnData( "s" );
        sleep( 10 );
        sendCommand( "0" );
        sendCommand( "0" );
        sleep( 10 );
        sendCommand( "0" );
        sendCommand( "0" );
        setTimeout( 500 );
    }

    /**
     * Schlie�t den Kommunikationskanal zum LabPro-Me�ger�t und setzt zuvor
     * das Ger�t in den Grundzustand zur�ck.
     **/
    public void close() {
        if ( io!=null ) {
            reset();
            io.removeListener( iolistener );
            io.close();
            io = null;
        }
    }

    private final static int FIFO_SIZE = 16;
    private Answer[] answers = new Answer[FIFO_SIZE];
    private int head = 0, tail = 0;
    
    /**
     * Diese Methode wartet - maximal bis zum eingestellten Timeout - auf
     * eine Antwort durch das Ger�t. Bis die Antwort eintrifft wird der Thread,
     * in dem diese Methode aufgerufen wird, angehalten.
     *
     * @return Antwort des Me�ger�tes als Instanz der <code>Answer</code>-Klasse
     **/
    protected synchronized Answer getAnswer() {
        if ( head==tail ) {
            try {
                wait( timeout );
            } catch ( InterruptedException e ) {
            }
        }
        Answer theAnswer = null;
        if ( head!=tail ) {
            theAnswer = answers[tail++];
            if ( tail>=FIFO_SIZE )
                tail = 0;
        }
        notifyAll();
        return theAnswer;
    }

    /**
     * Einspeisen der Antwort des Me�ger�tes und Aufwecken von Threads, die
     * auf die Antwort warten.
     **/
    protected void putAnswer( Answer a ) {
        synchronized( this ) {
            int next = head+1;
            if ( next>=FIFO_SIZE )
                next = 0;
            if ( head!=next ) {
                answers[head] = a;
                head = next;
                if ( DEBUG ) {
                    int count = head>=tail?head-tail:head-tail+FIFO_SIZE;
                    System.out.println( "LabProDev.putAnswer: FIFO load="
                                        +count+"/"+(FIFO_SIZE-1) );
                }
            } else {
                if ( DEBUG )
                    System.out.println( "LabProDev.putAnswer: FIFO overflow!" );
            }
            notifyAll();
        }
        NotificationCenter.sharedCenter().publish( this, NOTIFY_DATA_RECEIVED, a );
    }

    protected synchronized void clearBuffer() {
        head = tail = 0;
    }
    
    protected class LabProListener implements LabProEventListener {
        public void incommingData( Answer answer ) {
            if ( DEBUG )
                System.out.println( "LabProDev.incommingData: "+answer.toString() );
            putAnswer( answer );
        }
    }
    
    protected void finalize() throws Throwable {
        close();
    }

    /**
     * Diese Methode sendet einen Kommandostring mit dem angegebenen Inhalt
     * an das LabPro-Ger�t. Auf eine Antwort wird nicht gewartet.
     *
     * @return <code>true</code> wenn das Kommando zum Ger�t geschickt
     *         werden konnte.
     **/
    protected boolean sendCommand( String cmd ) {
        if ( DEBUG )
            System.out.println( "LabProDev.sendCommand: s{"+cmd+"}" );
        return io.writelnData( "s{"+cmd+"}" );
    }

    /**
     * Diese Methode sendet einen Kommandostring mit dem angegebenen Inhalt
     * an das LabPro-Ger�t und wartet - maximal bis zum Timeout - auf eine
     * Antwort.
     *
     * @return <code>true</code> wenn das Kommando zum Ger�t geschickt
     *         werden konnte.
     **/
    protected String sendCommandAndWait( String cmd ) {
        if ( sendCommand( cmd ) )
            return readAnswer();
        else
            return null;
    }

    /**
     * Diese Methode ist nur ein Wrapper um <code>getAnswer()</code> und
     * liefert anstatt einer <code>Answer</code>-Instanz den reinen
     * Antwortstring zur�ck. Sonst keine Unterschiede zu
     * <code>getAnswer()</code>
     *
     * @see #getAnswer()
     **/
    protected String readAnswer() {
        Answer a = getAnswer();
        if ( a!=null )
            return a.getData();
        else
            return null;
    }

    /**
     * Hilfsmethode, legt den aktuellen Thread eine bestimmte Zeit auf Eis.
     *
     * @param ms Zeit in Millisekunden, die der Thread schlafen soll
     * @return <code>true</code>, wenn der Thread die angegebene Zeit
     *         schlafend verbracht hat, <code>false</code> wenn er vor
     *         Ablauf der Zeit unterbrochen wurde.
     **/
    protected boolean sleep( long ms ) {
        try {
            Thread.sleep( ms );
        } catch ( InterruptedException e ) {
            return false;
        }
        return true;
    }

    private String[] decompbuf = new String[7];

    /**
        * Convenience-Methode zu <code>decomposeAnswer()</code>
     *
     * @see #decomposeAnswer(String)
     **/
    public String[] decomposeAnswer( Answer answer ) {
        return decomposeAnswer( answer.getData() );
    }

    /**
     * Zerteilen eines Antwortstrings in seine einzelnen Bestandteile (im
     * Allgemeinen sind das Me�werte)
     *
     * @return Array von Strings, dessen Gr��e von der Anzahl Elemente im
     *         Antwortstring abh�ngt. Oder <code>null</code> falls die
     *         Antwort ebenfalls <code>null</code> war.
     **/
    public String[] decomposeAnswer( String answer ) {
        if ( answer==null )
            return null;

        char ch;
        int l=0, r=0, idx=0;
        int strlen = answer.length();

        while ( idx<7 && l<strlen ) {
            while ( l<strlen ) {
                ch = answer.charAt( l );
                if ( ch=='{' || ch==',' || ch<=' ' )
                    l++;
                else
                    break;
            }
            r = l+1;
            while ( r<strlen ) {
                ch = answer.charAt( r );
                if ( ch=='}' || ch==',' || ch<=' ' )
                    break;
                else
                    r++;
            }
            if ( r-l>1 )
                decompbuf[idx++] = answer.substring( l, r );
            l = r;
        }

        String[] result = new String[idx];
        for ( int i=0; i<idx; i++ )
            result[i] = decompbuf[i];
        return result;
    }   

    public String[] decomposeLongAnswer( String answer ) {
        if ( answer==null )
            return null;

        char ch;
        int l=0, r=0, idx=0;
        int strlen = answer.length();
        Vector tmp = new Vector( Math.max( strlen/10, 10 ) );

        while ( l<strlen ) {
            while ( l<strlen ) {
                ch = answer.charAt( l );
                if ( ch=='{' || ch==',' || ch<=' ' )
                    l++;
                else
                    break;
            }
            r = l+1;
            while ( r<strlen ) {
                ch = answer.charAt( r );
                if ( ch=='}' || ch==',' || ch<=' ' )
                    break;
                else
                    r++;
            }
            if ( r-l>1 )
                tmp.add( answer.substring( l, r ) );
            l = r;
        }

        String[] result = new String[tmp.size()];
        for ( int i=0; i<tmp.size(); i++ )
            result[i] = (String)tmp.get( i );
        return result;
    }
}
