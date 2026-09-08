//
//  LabProIO.java
//  jpakma
//
//  Created by Stefan Schoenberger on Wed Nov 20 2002.
//  Copyright (c) 2002 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.measle.dev;

import java.util.*;
import java.io.*;
import com.fazecast.jSerialComm.*;


public class LabProIO {
    private final static boolean DEBUG = false;
    private final static boolean DEBUG2 = false;
    private InputStream inputStream = null;
    private OutputStream outputStream = null;
    private SerialPort serialPort = null;
    private SerialReader serialReader = null;
    private boolean running = true;
    private Vector listeners = null;
    private Answer answer = null;

    public LabProIO( SerialPort port ) {
        this.serialPort = port;
        inputStream = serialPort.getInputStream();
        outputStream = serialPort.getOutputStream();
        serialReader = new SerialReader();
        serialPort.addDataListener( serialReader );
    }

    public void addListener( LabProEventListener listener ) {
        if ( listeners==null )
            listeners = new Vector();
        synchronized( listeners ) {
            if ( !listeners.contains( listener ) )
                listeners.add( listener );
        }
    }

    public void removeListener( LabProEventListener listener ) {
        if ( listener==null )
            return;
        synchronized( listeners ) {
            if ( listeners.contains( listener ) )
                listeners.remove( listener );
            if ( listeners.size()==0 )
                listeners = null;
        }
    }

    protected void fireIncommingDataEvent( Answer answer ) {
        if ( listeners==null )
            return;
        if ( DEBUG2 ) System.out.println( "LabProIO.read: "+answer.toString() );
        Object[] ls = listeners.toArray();
        for ( int i=0; i<ls.length; i++ ) {
            LabProEventListener l = (LabProEventListener)ls[i];
            l.incommingData( answer );
        }
    }

    public void sendBreak() {
        if (serialPort != null) {
            serialPort.setBreak();
            try {
                Thread.sleep(1000);
            } catch (InterruptedException e) {}
            serialPort.clearBreak();
        }
    }

    public void close() {
        running = false;
        if ( serialPort==null )
            return;
        try {
            serialPort.removeDataListener();
            outputStream.close();
            inputStream.close();
        } catch ( IOException e ) {
        }
        serialPort = null;
        serialReader.dump();
    }

    protected void finalize() throws Throwable {
        close();
    }
    
    public boolean initialize() {
        if ( serialReader!=null )
            serialReader.clear();
        return true;
    }

    public boolean writeData( byte[] data ) {
        try {
            outputStream.write( data );
        } catch ( IOException e ) {
            System.out.println( "writeData failed" );
            return false;
        }
        return true;
    }

    public boolean writeData( String data ) {
        if ( DEBUG2 ) System.out.println( "LabProIO.write: "+data );
        return writeData( data.getBytes() );
    }

    public boolean writelnData( String data ) {
        return writeData( data+"\r" );
    }

    // -----
    
    protected class SerialReader implements SerialPortDataListener {
        private StringBuffer buf = new StringBuffer( 64 );
        private StringBuffer log = null;

        public SerialReader() {
            if ( DEBUG2 )
                log = new StringBuffer( 10000 );
        }

        public int getListeningEvents() { return SerialPort.LISTENING_EVENT_DATA_AVAILABLE; }

        public void serialEvent( SerialPortEvent event ) {
            if (event.getEventType() != SerialPort.LISTENING_EVENT_DATA_AVAILABLE)
                return;
            
            if ( DEBUG )
                System.out.println( "SerialPortEvent: data available" );
            while ( true ) {
                try {
                    int data = inputStream.read();
                    if ( data==-1 )
                        break;
                    stuff( (char)data );
                } catch ( IOException ex ) {
                    System.err.println( ex );
                    return;
                }
            }
        }

        protected void stuff( char data ) {
            if ( DEBUG2 )
                log.append( data );
            if ( DEBUG )
                System.out.println( "< "+((int)data)+" "+data );
            String a = null;
            synchronized ( this ) {
                if ( data=='\r' ) {
                    a = buf.toString();
                    buf = new StringBuffer( 64 );
                } else if ( data!='\n' && data>0 ) {
                    buf.append( data );
                }
            }
            if ( a!=null ) {
                fireIncommingDataEvent( new Answer( a ) );
            }
        }

        public void dump() {
            if ( DEBUG2 ) {
                System.out.println( "\n"+log.toString()+"\n" );
                log = new StringBuffer( 10000 );
            }
        }

        public synchronized void clear() {
            buf = new StringBuffer( 64 );
        }
    }
}
