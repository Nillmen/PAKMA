//
//  MeasurementBuffer.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Mon Jun 21 2004.
//  Copyright (c) 2004 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.measle;

import java.util.*;
import java.io.*;
import java.net.*;
import java.util.zip.*;
import java.text.DateFormat;
import de.uniwuerzburg.physik.pakma.util.*;

public class MeasurementBuffer {
    private final static boolean DEBUG = false;
    protected String xml = null;
    protected Vector channels = null;
    protected LinkedList data = new LinkedList();
    protected double timebase = 1.0;
    protected Date date = new Date();

    public static class DataBucket {
        public double[] data;
        
        public DataBucket( double[] data ) {
            if ( data!=null ) {
                double[] d = new double[data.length];
                for ( int i=0; i<data.length; i++ )
                    d[i] = data[i];
                this.data = d;
            } else
                this.data = data;
        }
        
        public double[] data() {
            return data;
        }
    }
    
    public MeasurementBuffer() {
        this( null );
    }
    
    public MeasurementBuffer( Channel[] ch ) {
        this( ch, null );
    }
    
    public MeasurementBuffer( Channel[] ch, String xml ) {
        this.xml = xml;
        if ( ch==null || ch.length==0 )
            return;
        channels = new Vector( ch.length );
        if ( DEBUG )
            System.out.print( "MeasurementBuffer: Channels=" );
        for ( int i=0; i<ch.length; i++ ) {
            Channel c = ch[i];
            channels.add( c.getName() );
            if ( DEBUG )
                System.out.print( c.getName()+" " );
        }
        if ( DEBUG )
            System.out.println( "" );
        int size = ch[0].size();
        double [] tmp = new double[ch.length];
        for ( int i=0; i<size; i++ ) {
            for ( int j=0; j<ch.length; j++ ) {
                // AUA! Der Buffer kennt derzeit nur double...
                Object o = ch[j].getValue( i );
                if ( o instanceof Number )
                    tmp[j] = ((Number)o).doubleValue();
                else {
                    if ( DEBUG )
                        System.out.println( "MeasurementBuffer: channel data class="
                                            +o.getClass().getName() );
                    tmp[j] = 0.0;
                }
            }
            add( tmp );
        }
    }
    
    public void clear() {
        clearData();
        channels = null;
    }
    
    public void clearData() {
        data.clear();
        xml = null;
    }
    
    public int size() {
        return data.size();
    }
    
    public void add( double[] m ) {
        add( new DataBucket( m ) );
    }
    
    public void add( DataBucket d ) {
        if ( DEBUG ) {
            System.out.print( "MeasurementBuffer: add" );
            double[] data = d.data();
            for ( int i=0; i<data.length; i++ )
                System.out.print( " "+data[i] );
            System.out.println( "" );
        }
        data.add( d );
        xml = null;
    }
    
    public void setTimebase( double ms ) {
        timebase = ms;
    }
    
    public double getTimebase() {
        return timebase;
    }
    
    public void setChannels( Vector channels ) {
        this.channels = channels;
    }
    
    public Vector getChannels() {
        return channels;
    }
    
    public Date date() {
        return date;
    }
    
    public void setDate( Date d ) {
        date = d;
    }
    
    public Iterator iterator() {
        return data.iterator();
    }
    
    public String toXML() {
        if ( xml==null ) {
            StringWriter w = new StringWriter();
            MeasurementFileWriter wr = new MeasurementFileWriter( w );
            wr.setProperty( MeasurementFileWriter.PROP_DATE,
                            DateFormat.getDateTimeInstance().format( date ) );
            wr.setProperty( MeasurementFileWriter.PROP_TIMEBASE,
                            String.valueOf( timebase ) );
            wr.write( this );
            xml = w.toString();
        }
        return xml;
    }
    
    public static MeasurementBuffer fromXML( String s ) {
        MeasurementFileReader rd = new MeasurementFileReader( new StringReader( s ) );
        Channel[] ch = rd.read();
        if ( ch==null || ch.length==0 )
            return null;
        MeasurementBuffer bf = new MeasurementBuffer( ch, s );
        s = rd.getProperty( MeasurementFileWriter.PROP_DATE );
        if ( s!=null ) {
            try {
                bf.setDate( DateFormat.getDateTimeInstance().parse( s ) );
            } catch ( Exception dateEx ) {
            }
        }
        s = rd.getProperty( MeasurementFileWriter.PROP_TIMEBASE );
        if ( s!=null ) {
            try {
                bf.setTimebase( Double.parseDouble( s ) );
            } catch ( Exception timebaseEx ) {
            }
        }
        return bf;
    }

    public void save( OutputStream os ) {
        try {
            GZIPOutputStream zs = new GZIPOutputStream( os );
            OutputStreamWriter wr = new OutputStreamWriter( zs );
            wr.write( toXML() );
            wr.close();
        } catch ( Exception ex ) {
            EventLog.out.put( EventLog.ERROR, this,
                              "Failed to write pmf: "
                              +ex.getMessage() );
        }
    }
    
    public void saveToURL( URL url ) {
        try {
            URLConnection uc = url.openConnection();
            uc.setDoOutput( true );
            uc.connect();
            save( uc.getOutputStream() );
        } catch ( Exception ex ) {
            EventLog.out.put( EventLog.ERROR, this,
                              "Failed to write pmf: "
                              +ex.getMessage() );
        }
    }

    public static MeasurementBuffer load( InputStream is ) {
        try {
            GZIPInputStream zs = new GZIPInputStream( is );
            InputStreamReader rd = new InputStreamReader( zs );
            StringBuffer bf = new StringBuffer( 32000 );
            int count;
            char buf[] = new char[128];
            while ( (count=rd.read( buf, 0, 128 ))>0 ) {
                bf.append( buf, 0, count );
            }
            return fromXML( bf.toString() );
        } catch ( Exception ex ) {
            EventLog.out.put( EventLog.ERROR, null,
                              "Failed to read pmf: "
                              +ex.getMessage() );
        }
        return null;
    }
    
    public static MeasurementBuffer loadFromURL( URL url ) {
        try {
            return load( url.openStream() );
        } catch ( Exception ex ) {
            EventLog.out.put( EventLog.ERROR, null,
                              "Failed to read pmf: "
                              +ex.getMessage() );
        }
        return null;
    }

    public void saveToFile( File f ) {
        try {
            save( new FileOutputStream( f ) );
        } catch ( Exception ex ) {
            EventLog.out.put( EventLog.ERROR, this,
                              "Failed to write pmf: "
                              +ex.getMessage() );
        }
    }

    public static MeasurementBuffer loadFromFile( File f ) {
        try {
            return load( new FileInputStream( f ) );
        } catch ( Exception ex ) {
            EventLog.out.put( EventLog.ERROR, null,
                              "Failed to read pmf: "
                              +ex.getMessage() );
        }
        return null;
    }
    
    public String toString() {
        StringBuffer s = new StringBuffer( 1024 );
        s.append( "MeasurementBuffer: size="+size()+" date="+date );
        s.append( " data=" );
        Iterator i = data.iterator();
        while ( i.hasNext() ) {
            DataBucket d = (DataBucket)i.next();
            s.append( "("+BufferedMeasleManager.arrayToString( d.data() )+")" );
        }
        return s.toString();
    }
}
