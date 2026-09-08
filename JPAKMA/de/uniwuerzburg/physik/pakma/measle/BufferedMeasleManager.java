//
//  BufferedMeasleManager.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Wed Feb 04 2004.
//  Copyright (c) 2004 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.measle;

import java.util.*;
import java.io.*;
import de.uniwuerzburg.physik.pakma.model.*;


public class BufferedMeasleManager implements MeasleManagerInterface, Subscriber {
    private final static boolean DEBUG = false;
    public final static String MODEL_MEASUREMENTS = "measurements";
    public final static String ATTR_MEASUREMENT = "data";
    public final static int HISTORY_SIZE = 4;
    static protected MeasleManager manager = null;
    protected Vector measurements = new Vector();
    protected MeasleManagerInterface proxy = null;
    protected final static MeasurementBuffer NULL_BUFFER = new MeasurementBuffer();

    public BufferedMeasleManager( Document doc ) {
        NotificationCenter.sharedCenter().subscribe( this, Document.NOTIFY_DOCUMENT_LOADED );
        NotificationCenter.sharedCenter().subscribe( this, Document.NOTIFY_DOCUMENT_CLEAR );
        if ( manager==null ) {
            if ( DEBUG )
                System.out.println( "BufferedMeasleManager(): new MeasleManager" );
            manager = new MeasleManager( doc );
            notificationEvent( doc, Document.NOTIFY_DOCUMENT_LOADED, this );
        } else {
            if ( DEBUG )
                System.out.println( "BufferedMeasleManager(): reusing MeasleManager" );
        }
        proxy = new MeasurementProxy( manager );
    }

    protected void finalize() throws Throwable {
        super.finalize();
        NotificationCenter.sharedCenter().unsubscribe( this, Document.NOTIFY_DOCUMENT_LOADED );
        NotificationCenter.sharedCenter().unsubscribe( this, Document.NOTIFY_DOCUMENT_CLEAR );
    }

    public void notificationEvent( Object source, String notification, Object data ) {
        if ( DEBUG )
            System.out.println( "BufferedMeasleManager.notificationEvent: "+notification );
        Document doc = getDocument();
        if ( source==doc ) {
            Model wm = doc.get( MODEL_MEASUREMENTS );
            int nbuf = -1;
            boolean bhist = true, bsave = true;
            if ( wm!=null ) {
                nbuf = wm.getInt( MeasleControlCenter.ATTR_HISTORY_BUFFER, -1 );
                bhist = wm.getBoolean( MeasleControlCenter.ATTR_HISTORY, true );
                //bsave = wm.getBoolean( MeasleControlCenter.ATTR_SAVE_HISTORY, true );
            }

            if ( notification==Document.NOTIFY_DOCUMENT_CLEAR ) {
                clearBuffers();
                realMeasurement( bhist );
            } else if ( notification==Document.NOTIFY_DOCUMENT_LOADED ) {
                loadBuffers();
                if ( nbuf>=0 ) {
                    if ( !replayBufferedMeasurement( nbuf ) )
                        realMeasurement( bhist );                        
                } else
                    realMeasurement( bhist );
            }
        }
    }

    public Document getDocument() {
        return manager!=null?manager.getDocument():null;
    }

    public boolean realMeasurement() {
        return realMeasurement( true );
    }

    protected boolean historyEnabled() {
        Document doc = getDocument();
        Model wm = doc.get( MODEL_MEASUREMENTS );
        if ( wm!=null )
            return wm.getBoolean( MeasleControlCenter.ATTR_HISTORY, true );
        else
            return true;
    }

    public boolean realMeasurement( boolean recordData ) {
        if ( DEBUG )
            System.out.println( "realMeasurement(): recordData="+recordData );
        if ( recordData )
            proxy = new MeasurementProxy( manager );
        else
            proxy = new NullProxy( manager );
        return true;
    }

    public boolean replayMeasurement( int history ) {
        MeasurementBuffer b = getHistoryBuffer( history );
        if ( DEBUG )
            System.out.println( "replayMeasurement(): history["+history+"]="+b );
        return replayBuffer( b );
    }

    public boolean replayBufferedMeasurement( int index ) {
        MeasurementBuffer b = getBuffer( index );
        if ( DEBUG )
            System.out.println( "replayBufferedMeasurement(): buffer["+index+"]="+b );
        return replayBuffer( b );
    }
    
    protected boolean replayBuffer( MeasurementBuffer buffer ) {
        if ( buffer==null )
            return false;
        proxy = new ReplayProxy( manager, buffer );
        return true;
    }

    // 0 -> letzter aufgezeichnete Puffer, 1 -> vorletzter, etc.
    public MeasurementBuffer getHistoryBuffer( int history ) {
        int i = measurements.size()-history-1;
        if ( i<0 || i>=measurements.size() )
            return null;
        return (MeasurementBuffer)measurements.get( i );
    }

    public MeasurementBuffer getBuffer( int index ) {
        if ( index<0 || index>=measurements.size() )
            return null;
        return (MeasurementBuffer)measurements.get( index );
    }

    public void setBuffer( int index, MeasurementBuffer buffer ) {
        if ( buffer==null ) {
            if ( index>=0 && index<measurements.size() ) {
                if ( DEBUG )
                    System.out.println( "setBuffer: removing #"+index );
                measurements.remove( index );
            }
        } else {
            if ( index<0 || index>=measurements.size() ) {
                if ( DEBUG )
                    System.out.println( "setBuffer: appending" );
                appendBuffer( buffer );
            } else {
                if ( DEBUG )
                    System.out.println( "setBuffer: exchanging #"+index );
                measurements.setElementAt( buffer, index );
            }
        }
        saveBuffers();
    }

    protected MeasurementBuffer setupBuffer() {
        return appendBuffer( new MeasurementBuffer() );
    }

    protected MeasurementBuffer appendBuffer( MeasurementBuffer buffer ) {
        if ( buffer!=null ) {
            if ( measurements.size()>HISTORY_SIZE )
                measurements.remove( 0 );
            measurements.add( buffer );
        }
        return buffer;
    }

    public boolean isValidBufferIndex( int idx ) {
        return idx>=0 && idx<measurements.size();
    }

    protected void clearBuffers() {
        measurements.clear();
        saveBuffers();
    }

    protected void saveBuffers() {
        Document doc = getDocument();
        if ( doc==null )
            return;
        Model m = doc.get( MODEL_MEASUREMENTS );
        if ( m==null ) {
            m = new Model( doc, MODEL_MEASUREMENTS );
            doc.put( m );
        }
        try {
            doc.beginTransaction();
            int i;
            for ( i=0; i<measurements.size(); i++ ) {
                MeasurementBuffer bf = (MeasurementBuffer)measurements.get( i );
                if ( bf==null || bf==NULL_BUFFER ) {
                    m.remove( ATTR_MEASUREMENT+i );
                } else {
                    m.put( ATTR_MEASUREMENT+i, bf.toXML() );
                }
            }
            while ( i<HISTORY_SIZE ) {
                m.remove( ATTR_MEASUREMENT+i++ );
            }
        } finally {
            doc.endTransaction();
        }
    }

    protected void loadBuffers() {
        measurements.clear();
        Document doc = getDocument();
        if ( doc==null )
            return;
        Model m = doc.get( MODEL_MEASUREMENTS );
        if ( m==null )
            return;
        for ( int i=0; i<HISTORY_SIZE; i++ ) {
            Object o = m.get( ATTR_MEASUREMENT+i );
            if ( o==null ) {
                continue;
            } else {
                MeasurementBuffer bf = MeasurementBuffer.fromXML( o.toString() );
                if ( bf!=null )
                    measurements.add( bf );
            }
        }
    }

    public static String arrayToString( double[] data ) {
        if ( data==null )
            return "<null>";
        else {
            StringBuffer s = new StringBuffer();
            for ( int i=0; i<data.length; i++ ) {
                if ( i>0 )
                    s.append( ", " );
                s.append( String.valueOf( data[i] ) ); 
            }
            return s.toString();
        }
    }

    public void setupMeasurement() {
        proxy.setupMeasurement();
    }

    public void tidyupMeasurement() {
        proxy.tidyupMeasurement();
    }
    
    public boolean defineMeasurement( Vector channels ) {
        return proxy.defineMeasurement( channels );
    }

    public boolean startMeasurement( double ms, int samples ) {
        return proxy.startMeasurement( ms, samples );
    }
    
    public boolean startMeasurement( double ms ) {
        return proxy.startMeasurement( ms );
    }
    
    public boolean stopMeasurement() {
        return proxy.stopMeasurement();
    }
    
    public double[] getMeasurement() {
        return proxy.getMeasurement();
    }

    public Vector getChannelNames() {
        return proxy.getChannelNames();
    }

    public Vector getAllChannelNames() {
        return proxy.getAllChannelNames();
    }

    private class NullProxy implements MeasleManagerInterface {
        protected MeasleManager mm;
        
        public NullProxy( MeasleManager mm ) {
            this.mm = mm;
        }
        
        protected MeasleManager getMeasleManager() {
            return mm;
        }

        public void setupMeasurement() {
            if ( DEBUG )
                System.out.println( "NullProxy.setupMeasurement" );
            mm.setupMeasurement();
        }

        public void tidyupMeasurement() {
            if ( DEBUG )
                System.out.println( "NullProxy.tidyupMeasurement" );
            mm.tidyupMeasurement();
        }

        public boolean defineMeasurement( Vector channels ) {
            return mm.defineMeasurement( channels );
        }
        
        public boolean startMeasurement( double ms, int samples ) {
            if ( DEBUG )
                System.out.println( "NullProxy.startMeasurement: dt="+ms+" N="+samples );
            return mm.startMeasurement( ms, samples );
        }
        
        public boolean startMeasurement( double ms ) {
            if ( DEBUG )
                System.out.println( "NullProxy.startMeasurement: dt="+ms );
            return mm.startMeasurement( ms );
        }
        
        public boolean stopMeasurement() {
            return mm.stopMeasurement();
        }
        
        public double[] getMeasurement() {
            return mm.getMeasurement();
        }
        
        public Vector getChannelNames() {
            return mm.getChannelNames();
        }

        public Vector getAllChannelNames() {
            return mm.getAllChannelNames();
        }
    }
    
    private class MeasurementProxy extends NullProxy {
        protected MeasurementBuffer measurement = null;

        public MeasurementProxy( MeasleManager mm ) {
            super( mm );
        }
        
        public boolean defineMeasurement( Vector channels ) {
            boolean ok = super.defineMeasurement( channels );
            if ( ok ) {
                if ( measurement==null ) {
                    if ( historyEnabled() )
                        measurement = setupBuffer();
                }
                if ( measurement!=null )
                    measurement.setChannels( channels );
            }
            return ok;
        }
        
        public boolean startMeasurement( double ms, int samples ) {
            boolean ok = super.startMeasurement( ms, samples );
            if ( ok ) {
                if ( measurement==null ) {
                    if ( historyEnabled() )
                        measurement = setupBuffer();
                }
                if ( measurement!=null )
                    measurement.setTimebase( ms );
            }
            return ok;
        }
        
        public boolean startMeasurement( double ms ) {
            if ( DEBUG )
                System.out.println( "MeasurementProxy.startMeasurement: dt="+ms );
            boolean ok = super.startMeasurement( ms );
            if ( ok ) {
                if ( measurement==null ) {
                    if ( historyEnabled() )
                        measurement = setupBuffer();
                }
                if ( measurement!=null )
                    measurement.setTimebase( ms );
            } else {
                if ( DEBUG )
                    System.out.println( "MeasurementProxy.startMeasurement: failed" );
            }
            return ok;
        }
        
        public boolean stopMeasurement() {
            boolean ok = super.stopMeasurement();
            if ( measurements!=null ) {
                if ( !ok || measurement.size()==0 ) {
                    measurements.remove( measurement );
                }
                if ( DEBUG ) {
                    StringWriter w = new StringWriter();
                    MeasurementFileWriter wr = new MeasurementFileWriter( w );
                    wr.write( measurement );
                    System.out.println( w.toString() );
                }
                saveBuffers();
            }
            measurement = null;
            return ok;
        }
        
        public double[] getMeasurement() {
            double[] data = super.getMeasurement();
            if ( data!=null ) {
                if ( DEBUG )
                    System.out.println( "MeasurementProxy.getMeasurement(): "
                                        +arrayToString( data ) );
                if ( measurement!=null )
                    measurement.add( data );
            } else {
                if ( DEBUG )
                    System.out.println( "MeasurementProxy.getMeasurement(): no data" );
            }
            return data;
        }

        public Vector getChannelNames() {
            return super.getChannelNames();
        }
    }
    
    private class ReplayProxy extends NullProxy {
        private MeasurementBuffer buffer = null;
        private Iterator iterator = null;

        public ReplayProxy( MeasleManager mm, MeasurementBuffer buffer ) {
            super( mm );
            this.buffer = buffer;
        }
    
        public boolean defineMeasurement( Vector channels ) {
            return true;
        }
        
        public boolean startMeasurement( double ms, int samples ) {
            return startMeasurement( ms );
        }
        
        public boolean startMeasurement( double ms ) {
            if ( DEBUG )
                System.out.println( "ReplayProxy.startMeasurement()" );
            iterator = buffer.iterator();
            return true;
        }
        
        public boolean stopMeasurement() {
            iterator = null;
            return true;
        }
        
        public double[] getMeasurement() {
            if ( iterator!=null && iterator.hasNext() ) {
                double[] data = ((MeasurementBuffer.DataBucket)iterator.next()).data();
                if ( DEBUG )
                    System.out.println( "ReplayProxy.getMeasurement(): "
                                        +arrayToString( data ) );
                return data;
            }
            return null;
        }

        public Vector getChannelNames() {
            return buffer.getChannels();
        }
    }
}
