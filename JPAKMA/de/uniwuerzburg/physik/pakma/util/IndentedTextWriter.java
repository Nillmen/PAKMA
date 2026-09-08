//
//  IndentedTextWriter.java
//  jpakma
//
//  Created by Stefan Schoenberger on Thu Dec 05 2002.
//  Copyright (c) 2002 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.util;


public class IndentedTextWriter {
    protected final static String INDENT = "    ";
    protected static final String NEWLINE = "\n";
    protected StringBuffer txt;
    protected String indentation;
    
    public IndentedTextWriter() {
        clear();
    }
    
    public void clear() {
        txt = new StringBuffer( 5000 );
        indentation = "";
    }
    
    public String toString() {
        return txt.toString();
    }

    /**
     * eine Zeile einf�gen
     **/
    protected void addLine( String s ) {
        if ( txt.length()>0 )
            txt.append( NEWLINE );
        txt.append( indentation );
        while ( s.length()>0 && s.charAt( 0 )=='\t' ) {
            txt.append( INDENT );
            s = s.substring( 1 );
        }
        txt.append( s );
    }

    public int length() {
        return txt.length();
    }

    /**
     * Zeile(n) einf�gen, Zeilenumbr�che werden beachtet
     **/
    public void add( String s ) {
        int i = 0, j;
        
        if ( s==null )
            return;
        
        while ( (j = s.indexOf( NEWLINE, i ))>=0 ) {
            addLine( s.substring( i, j ) );
            i = j+1;
            if ( i>=s.length() )
                return;
        }
        addLine( s.substring( i ) );
    }
    
    public void add( IndentedTextWriter writer ) {
        add( writer.toString() );
    }

    public void newLine() {
        if ( txt.length()>0 )
            txt.append( NEWLINE );
    }
    
    public void indent() {
        indentation += INDENT;
    }
    
    public void outdent() {
        int i = indentation.length()-INDENT.length();
        if ( i>0 )
            indentation = indentation.substring( 0, i );
        else
            indentation = "";
    }
}
