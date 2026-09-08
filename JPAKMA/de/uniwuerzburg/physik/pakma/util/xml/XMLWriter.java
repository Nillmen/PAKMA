package de.uniwuerzburg.physik.pakma.util.xml;

import java.util.*;
import java.io.*;


/**
 * XMLWriter
 *
 * @version $Revision: 1.7 $
 */

public class XMLWriter {
    protected final static int _START = -1;
    protected final static int _NULL = 0;
    protected final static int _ELEM = 1;

    protected PrintWriter wr;
    protected Stack element;
    protected int nesting;
    protected int state;
    protected boolean newLine;

    protected void indent() {
        if ( newLine )
            for ( int i=0; i<nesting; i++ )
                wr.print( "  " );
        newLine = false;
    }

    protected void print( String text ) {
        indent();
        wr.print( text );
    }

    protected void println( String text ) {
        indent();
        wr.println( text );
        newLine = true;
    }

    public XMLWriter( PrintWriter wr ) {
        this.wr = wr;
        element = new Stack();
        nesting = 0;
        newLine = true;
        state = _START;
    }    

    public void flush() {
        wr.flush();
    }

    public void xmlBegin( String topElement, String dtd ) {
        if ( state==_START ) {
            state = _NULL;
            println( "<?xml version='1.0'?>" );
            println( "<!DOCTYPE "+topElement+" SYSTEM '"+dtd+"'>" );
            println( "" );
            xmlElementOpen( topElement );
        }
    }

    public void xmlEnd() {
        if ( state == _ELEM )
            println( ">" );
        xmlElementClose();
    }

    public void xmlElementOpen( String name ) {
        if ( state == _ELEM )
            println( ">" );
        print( "<"+name );
        nesting++;
        element.push( new String( name ) );
        state = _ELEM;
    }

    public void xmlAttribute( String key, String value ) {
        if ( state == _ELEM )
            print( " "+key+"=\""+value+"\"" );
    }

    public void xmlText( String text ) {
        if ( state == _ELEM )
            println( ">" );
        state = _NULL;
        println( quotedString( text ) );
    }

    public void xmlElementClose() {
        if ( state == _ELEM )
            println( ">" ); 
        if ( !element.empty() ) {
            nesting--;
            println( "</"+((String)element.pop())+">" );
        }
        state = _NULL;
    }

    public void xmlElement( String name, String text ) {
        if ( state == _ELEM )
            println( ">" );
        println( "<"+name+">"+quotedString( text )+"</"+name+">" );
        state = _NULL;
    }

    protected String quotedString( String text ) {
        StringWriter sw = new StringWriter( text.length() );
        StringReader sr = new StringReader( text );
        int ch;

        try {
            while ( true ) {
                ch = sr.read();
                if ( ch==-1 )
                    break;
                if ( ch=='&' || ch=='<' || ch=='>' || ch<=' ' ) {
                    sw.write( "&#" );
                    sw.write( Integer.toString( ch ) );
                    sw.write( ';' );
                } else if ( ch=='\\' ) {
                    sw.write( "\\\\" );
                } else
                    sw.write( ch );
            }
            sw.close();
        } catch ( IOException e ) {
            return text;
        }

        return sw.toString();
    }
}
