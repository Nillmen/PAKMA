package de.uniwuerzburg.physik.pakma.pme.script;


import java.io.*;


/**
 * Tokenizer f�r PASCL, �hnlich dem Java StreamTokenizer
 *
 * @version $Revision: 1.9 $
 **/

public class Tokenizer {
    public final static int TT_EOF = -1;
    public final static int TT_EOL = -2;
    public final static int TT_REAL = -3;
    public final static int TT_INTEGER = -4;
    public final static int TT_STRING = -5;
    public final static int TT_IDENT = -6;

    protected final static int S_START = 0;
    protected final static int S_STRING = 1;
    protected final static int S_STRING_CONT = 2;
    protected final static int S_IDENT = 3;
    protected final static int S_IDENT_CONT = 4;
    protected final static int S_INT = 5;
    protected final static int S_INT_CONT = 6;
    protected final static int S_REAL = 7;
    protected final static int S_REAL_PREDOT = 8;
    protected final static int S_REAL_POSTDOT = 9;
    protected final static int S_REAL_EXP = 10;
    protected final static int S_REAL_EXP_SIGN = 11;
    protected final static int S_REAL_EXP_PREDOT = 12;
    protected final static int S_REAL_EXP_POSTDOT = 13;
    protected final static int S_EOLCOMMENT = 14;
    protected final static int S_SLASHCOMMENT = 15;
    protected final static int S_STARCOMMENT = 16;
    protected final static int S_STARCOMMENT_TAIL = 17;

    protected CharReader reader;

    protected long intval ;
    protected double realval;
    protected StringBuffer stringval = new StringBuffer();

    protected double mantisse;
    protected double exponent;
    protected double pow;
    protected double sign;

    protected int token = TT_EOF;
    protected boolean ungetToken = false;
    protected int quoteChar = '"';
    protected int commentChar = '#';
    protected long tokenCol = 0;
    protected long tokenPos = 0;
    protected int state = S_START;
    protected boolean eolSignificant = true;
    protected boolean slashStarComment = false;
    protected boolean slashSlashComment = false;

    public Tokenizer( Reader r ) {
        this.reader = new CharReader( r );
    }

    public void setQuoteChar( int ch ) {
        quoteChar = ch;
    }

    public void setCommentChar( int ch ) {
        commentChar = ch;
    }

    public void setEolIsSignificant( boolean b ) {
        eolSignificant = b;
    }

    public void setSlashSlashComments( boolean b ) {
        slashSlashComment = b;
    }

    public void setSlashStarComments( boolean b ) {
        slashStarComment = b;
    }

    public long getIntegerValue() {
        return intval;
    }

    public double getRealValue() {
        return realval;
    }

    public String getStringValue() {
        return stringval.toString();
    }

    public int nextToken() {
        if ( !ungetToken )
            token = getNextToken();
        ungetToken = false;

        return token;
    }

    public long getRow() {
        return reader.getRow();
    }

    public long getColumn() {
        return tokenCol;
    }

    public long getPosition() {
        return tokenPos;
    }

    protected int getNextToken() {
        while ( true ) {
            int ch = reader.getChar();
            switch ( state ) {
            case S_START:
                if ( ch=='\n' && eolSignificant )
                    return TT_EOL;
                else if ( ch>' ' ) {
                    tokenCol = reader.getColumn();
                    tokenPos = reader.getPosition();
                    if ( ch==quoteChar )
                        state = S_STRING;
                    else if ( isNum( ch ) ) {
                        reader.ungetChar( ch );
                        state = S_INT;
                    } else if ( ch=='.' ) {
                        reader.ungetChar( ch );
                        state = S_REAL;
                    } else if ( ch==commentChar ) {
                        state = S_EOLCOMMENT;
                    } else if ( ch=='/' ) {
                        state = S_SLASHCOMMENT;
                    } else {
                        reader.ungetChar( ch );
                        state = S_IDENT;
                    }
                } else if ( ch<0 )
                    return TT_EOF;
                break;
            case S_EOLCOMMENT:
                if ( ch<0 || ch=='\n' )
                    state = S_START;
                break;
            case S_STRING:
                stringval = new StringBuffer();
                state = S_STRING_CONT;
                // fall through!
            case S_STRING_CONT:
                if ( ch<0 || ch==quoteChar ) {
                    state = S_START;
                    return TT_STRING;
                } else {
                    if ( ch=='\\' ) {
                        ch = reader.getChar();
                        switch ( ch ) {
                        case 'n': ch = '\n'; break;
                        case 'r': ch = '\r'; break;
                        case 't': ch = '\t'; break;
                        }
                    }
                    if ( ch>=0 )
                        stringval.append( (char)ch );
                }
                break;
            case S_SLASHCOMMENT:
                if ( ch=='/' && slashSlashComment )
                    // war wirklich ein '//'
                    state = S_EOLCOMMENT;
                else if ( ch=='*' && slashStarComment )
                    // n�, das war ein /* */-Kommentar
                    state = S_STARCOMMENT;
                else {
                    // falscher Alarm
                    state = S_START;
                    reader.ungetChar( ch );
                    stringval = new StringBuffer( String.valueOf( '/' ) );
                    return '/';
                }
                break;
            case S_STARCOMMENT:
                if ( ch=='*' )
                    state = S_STARCOMMENT_TAIL;
                break;
            case S_STARCOMMENT_TAIL:
                if ( ch=='/' )
                    state = S_START;
                else if ( ch!='*' )
                    state = S_STARCOMMENT;
                break;
            case S_IDENT:
                if ( isIdent( ch ) ) {
                    stringval = new StringBuffer();
                    stringval.append( (char)ch );
                    state = S_IDENT_CONT;
                } else {
                    state = S_START;
                    stringval = new StringBuffer( String.valueOf( (char)ch ) );
                    return ch;
                }
                break;
            case S_IDENT_CONT:
                if ( isIdent( ch ) || isNum( ch ) )
                    stringval.append( (char)ch );
                else {
                    reader.ungetChar( ch );
                    state = S_START;
                    return TT_IDENT;
                }
                break;
            case S_REAL:
                mantisse = exponent = 0.0;
                pow = 1.0;
                if ( ch=='.' ) {
                    // hmm... k�nnte ein einzelnes Token sein!
                    ch = reader.getChar();
                    if ( isNum( ch ) )
                        state = S_REAL_POSTDOT;
                    else {
                        state = S_START;
                        reader.ungetChar( ch );
                        return '.';
                    }
                } else {
                    reader.ungetChar( ch );
                    state = S_REAL_PREDOT;
                }
                break;
            case S_REAL_PREDOT:
                if ( isNum( ch ) ) {
                    mantisse = mantisse*10.0 + (ch-'0');
                } else if ( ch=='.' )
                    state = S_REAL_POSTDOT;
                else if ( ch=='E' || ch=='e' )
                    state = S_REAL_EXP;
                else {
                    reader.ungetChar( ch );
                    realval = mantisse;
                    state = S_START;
                    return TT_REAL;
                }
                break;
            case S_REAL_POSTDOT:
                if ( isNum( ch ) ) {
                    pow *= 10.0;
                    mantisse = mantisse + (ch-'0')/pow;
                } else if ( ch=='E' || ch=='e' )
                    state = S_REAL_EXP;
                else {
                    reader.ungetChar( ch );
                    realval = mantisse;
                    state = S_START;
                    return TT_REAL;
                }
                break;
            case S_REAL_EXP:
                exponent = 0.0;
                pow = sign = 1.0;
                if ( ch=='-' )
                    sign = -sign;
                else if ( ch!='+' )
                    reader.ungetChar( ch );
                state = S_REAL_EXP_PREDOT;
                break;
            case S_REAL_EXP_PREDOT:
                if ( isNum( ch ) )
                    exponent = exponent*10.0 + (ch-'0');
                else if ( ch=='.' )
                    state = S_REAL_EXP_POSTDOT;
                else {
                    reader.ungetChar( ch );
                    realval = mantisse*Math.pow( 10.0, sign*exponent );
                    state = S_START;
                    return TT_REAL;
                }
                break;
            case S_REAL_EXP_POSTDOT:
                if ( isNum( ch ) ) {
                    pow *= 10.0;
                    exponent = exponent + (ch-'0')/pow;
                } else {
                    reader.ungetChar( ch );
                    realval = mantisse*Math.pow( 10.0, sign*exponent );
                    state = S_START;
                    return TT_REAL;
                }
                break;
            case S_INT:
                intval = 0;
                reader.ungetChar( ch );
                state = S_INT_CONT;
                break;
            case S_INT_CONT:
                if ( isNum( ch ) )
                    intval = intval*10 + (ch-'0');
                else if ( ch=='.' || ch=='E' || ch=='e' ) {
                    reader.ungetChar( ch );
                    mantisse = (double)intval;
                    exponent = 0.0;
                    pow = sign = 1.0;
                    state = S_REAL_PREDOT;
                } else {
                    reader.ungetChar( ch );
                    state = S_START;
                    return TT_INTEGER;
                }
                break;
            default:
                System.out.println( "Tokenizer Error! State="+state
                                    +" Char="+((char)ch) );
                state = S_START;
                break;
            }
        }
    }

    public void pushBack() {
        ungetToken = true;
    }

    protected boolean isNum( int ch ) {
        return ch>='0' && ch<='9';
    }

    protected boolean isIdent( int ch ) {
        return ch>127 || (ch>='A'&&ch<='Z') || (ch>='a'&&ch<='z') || ch=='_';
    }


    static class CharReader {
        private Reader reader;
        private int unget = -1;
        private long row = 1;
        private long col = 0;
        private long count = 0;
        private int tabStep = 8;

        public CharReader( Reader r ) {
            this.reader = r;
        }

        public long getRow() {
            return row;
        }

        public long getColumn() {
            return col;
        }

        public long getPosition() {
            return count-1;
        }

        public void setTabWidth( int width ) {
            tabStep = width;
        }

        public int getTabWidth() {
            return tabStep;
        }

        public int getChar() {
            int ch;

            if ( unget>=0 ) {
                ch = unget;
                unget = -1;
            } else {
                try {
                    while ( true ) {
                        ch = reader.read();
                        count++;
                        switch ( ch ) {
                        case '\n':
                            row++;
                            col = 0;
                            break;
                        case '\r':
                            continue;
                        case '\t':
                            col += tabStep - col%tabStep;
                            break;
                        default:
                            col++;
                            break;
                        }
                        break;
                    }
                } catch ( IOException e ) {
                    ch = -1;
                }
            }
            return ch;
        }

        public void ungetChar( int ch ) {
            unget = ch;
        }
    }
}
