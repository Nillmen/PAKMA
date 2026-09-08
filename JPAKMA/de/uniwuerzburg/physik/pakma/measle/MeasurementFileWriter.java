//
//  MeasurementFileWriter.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Wed Jun 09 2004.
//  Copyright (c) 2004 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.measle;

import java.util.*;
import java.io.*;

public class MeasurementFileWriter {
    public final static String PROP_DATE = "info.date";
    public final static String PROP_AUTHOR = "info.author";
    public final static String PROP_COMMENT = "info.comment";
    public final static String PROP_TIMEBASE = "timebase.value";
    private Writer writer;
    private Properties properties = null;

    public MeasurementFileWriter( Writer writer ) {
        this( writer, null );
    }

    public MeasurementFileWriter( Writer writer, Properties properties ) {
        this.writer = writer;
        setProperties( properties );
    }

    public void setProperties( Properties properties ) {
        this.properties = properties;
    }

    public void write( MeasurementBuffer data ) {
        if ( writer==null )
            return;

        PrintWriter pw;
        if ( writer instanceof PrintWriter )
            pw = (PrintWriter)writer;
        else
            pw = new PrintWriter( writer );
        SimpleXMLWriter w = new SimpleXMLWriter( pw );
        w.openElement( "pakma-measurement" );
        writeHeader( w, data );
        writeData( w, data );
        w.closeElement( "pakma-measurement" );
        w.flush();
    }

    protected void writeHeader( SimpleXMLWriter w, MeasurementBuffer data ) {
        String value;

        w.openElement( "header" );

        if ( (value = getProperty( PROP_DATE ))!=null )
            w.printElement( "info", "key", "date", "value", value );
        if ( (value = getProperty( PROP_AUTHOR ))!=null )
            w.printElement( "info", "key", "author", "value",  value );
        if ( (value = getProperty( PROP_COMMENT ))!=null )
            w.printElement( "info", "key", "comment", "value", value );
        if ( (value = getProperty( PROP_TIMEBASE ))!=null ) {
            String unit = getProperty( "timebase.unit" );
            w.printElement( "timebase", "value", value,
                            unit!=null?"unit":null, unit );
        }

        Vector channels = data.getChannels();
        for ( int i=0; i<channels.size(); i++ ) {
            w.println( "<source idx=\""+i+"\" name=\""+channels.get(i)+"\"/>" );
        }
        w.closeElement( "header" );
    }

    protected String getProperty( String key ) {
        if ( properties!=null )
            return properties.getProperty( key, null );
        else
            return null;
    }

    protected void setProperty( String key, String value ) {
        if ( key==null || value==null )
            return;
        if ( properties==null )
            properties = new Properties();
        properties.setProperty( key, value );
    }

    protected void writeData( SimpleXMLWriter w, MeasurementBuffer data ) {
        int n = 0;
        Iterator i = data.iterator();

        w.openElement( "data" );
        while ( i.hasNext() ) {
            MeasurementBuffer.DataBucket b = (MeasurementBuffer.DataBucket)i.next();
            double[] d = b.data();
            w.openElement( "item", "time", String.valueOf( n++ ) );
            for ( int j=0; j<d.length; j++ ) {
                w.println( "<real source=\""+j+"\" value=\""+d[j]+"\"/>" );
            }
            w.closeElement( "item" );
        }
        w.closeElement( "data" );
    }

    private static class SimpleXMLWriter {
        private int nesting = 0;
        private PrintWriter out;
        
        public SimpleXMLWriter( PrintWriter out ) {
            this.out = out;
        }
        
        public void println( String text ) {
            if ( text!=null ) {
                printIndent();
                out.println( text );
            }
        }
        
        protected void printIndent() {
            for ( int i=0; i<nesting; i++ )
                out.print( "  " );
        }
        
        protected void printAttribute( String attrName, String attrValue ) {
            if ( attrName!=null ) {
                out.print( " "+attrName+"=\"" );
                if ( attrValue!=null )
                    out.print( attrValue );
                out.print( "\"" );
            }
        }
        
        public void openElement( String tag, String attrName, String attrValue ) {
            printIndent();
            ++nesting;
            out.print( "<"+tag );
            printAttribute( attrName, attrValue );
            out.println( ">" );
        }
        
        public void openElement( String tag ) {
            openElement( tag, null, null );
        }
        
        public void closeElement( String tag ) {
            --nesting;
            printIndent();
            out.println( "</"+tag+">" );
        }
        
        public void printElement( String tag,
                                  String attrName1, String attrValue1,
                                  String attrName2, String attrValue2,
                                  String attrName3, String attrValue3 ) {
            printIndent();
            out.print( "<"+tag );
            printAttribute( attrName1, attrValue1 );
            printAttribute( attrName2, attrValue2 );
            printAttribute( attrName3, attrValue3 );
            out.println( "/>" );
        }
        
        public void printElement( String tag,
                                  String attrName1, String attrValue1,
                                  String attrName2, String attrValue2 ) {
            printElement( tag, attrName1, attrValue1, attrName2, attrValue2, null, null );
        }
        
        public void printElement( String tag,
                                  String attrName, String attrValue ) {
            printElement( tag, attrName, attrValue, null, null, null, null );
        }
        
        public void flush() {
            out.flush();
        }
    }
}
