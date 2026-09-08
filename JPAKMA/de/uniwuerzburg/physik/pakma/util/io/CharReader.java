package de.uniwuerzburg.physik.pakma.util.io;

import java.io.*;


/**
 * Ein dem PushbackReader aehnlicher Text-Reader mit der Moeglichkeit
 * Zeichen in den Eingabestrom zurueckstellen zu koennen.
 *
 * @version $Revision: 1.3 $
 **/

public class CharReader {
    public final static int EOF = -1;
    
    private final static int MAX_UNGET = 4;
    private LineNumberReader rd;
    private int ungetCount = 0;
    private int[] ungetBuffer = new int[MAX_UNGET];

    public CharReader( Reader rd ) {
        if ( rd instanceof LineNumberReader )
            this.rd = (LineNumberReader)rd;
        else
            this.rd = new LineNumberReader( rd );
    }

    public CharReader( InputStream in ) {
        this( new BufferedReader( new InputStreamReader( in ) ) );
    }

    public int read() {
        try {
            if ( ungetCount==0 )
                return rd.read();
            else
                return ungetBuffer[--ungetCount];
        } catch ( IOException e ) {
            return EOF;
        }
    }

    public int get() {
        return read();
    }

    public int unread( int c ) {
        if ( ungetCount<MAX_UNGET )
            ungetBuffer[ungetCount++] = c;
        else
            c = EOF;
        return c;
    }

    public int unget( int c ) {
        return unread( c );
    }

    public int getLineNumber() {
        return rd.getLineNumber()+1;
    }
}
