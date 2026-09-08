package de.uniwuerzburg.physik.pakma.pme.script;


/**
 * Token-Klasse
 *
 * @version $Revision: 1.6 $
 **/


public class Token {
    private Object source;
    private int id;
    private String text;
    private long pos;
    private long row;
    private long col;

    public final static Token EOF = new Token( null,
                                               ScriptScanner.T_EOF,
                                               "<EOF>" );

    protected Token( Object source, int id, String text ) {
        this( source, id, text, -1, -1, -1 );
    }

    protected Token( Object source, int id, String text,
                     long pos, long row, long col ) {
        this.source = source;
        this.id = id;
        this.text = text;
        this.pos = pos;
        this.row = row;
        this.col = col;
    }

    public Object getSource() {
        return source;
    }

    public int getID() {
        return id;
    }

    public String getText() {
        return text;
    }

    public double getRealValue() {
        return Double.NaN;
    }

    public long getIntValue() {
        return 0;
    }

    public long getRow() {
        return row;
    }

    public long getColumn() {
        return col;
    }

    public long getPosition() {
        return pos;
    }

    public String toString() {
        return getText();
    }
}

class SimpleToken extends Token {
    public SimpleToken( Object source, int id, String text ) {
        super( source, id, text );
    }

    public SimpleToken( Object source, int id, String text,
                        long pos, long row, long col ) {
        super( source, id, text, pos, row, col );
    }
}

class StringToken extends Token {
    public StringToken( Object source, String str ) {
        super( source, ScriptScanner.T_STRING, str );
    }

    public StringToken( Object source, String str,
                        long pos, long row, long col ) {
        super( source, ScriptScanner.T_STRING, str, pos, row, col );
    }
}

class IdentToken extends Token {
    public IdentToken( Object source, String ident ) {
        super( source, ScriptScanner.T_IDENT, ident );
    }

    public IdentToken( Object source, String ident,
                       long pos, long row, long col ) {
        super( source, ScriptScanner.T_IDENT, ident, pos, row, col );
    }
}

class RealToken extends Token {
    private double value;

    public RealToken( Object source, double value, String text ) {
        this( source, value, text, -1, -1, -1 );
    }

    public RealToken( Object source, double value, String text,
                      long pos, long row, long col ) {
        super( source, ScriptScanner.T_REAL, text, pos, row, col );
        this.value = value;
    }

    public double getRealValue() {
        return value;
    }

    public String getText() {
        return String.valueOf( value );
    }
}

class IntegerToken extends Token {
    private long value;

    public IntegerToken( Object source, long value, String text ) {
        this( source, value, text, -1, -1, -1 );
    }

    public IntegerToken( Object source, long value, String text,
                         long pos, long row, long col ) {
        super( source, ScriptScanner.T_INTEGER, text, pos, row, col );
        this.value = value;
    }

    public long getIntValue() {
        return value;
    }

    public String getText() {
        return String.valueOf( value );
    }
}
