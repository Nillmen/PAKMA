/*
 * Scanner fuer PASCL = PAKMA Application Scripting Language
 *
 * Stefan Schoenberger
 */

package de.uniwuerzburg.physik.pakma.pme.script;

import java.io.*;
import java.util.*;

public class PASCLScanner implements ScriptScanner {
    public final static char QUOTE_CHAR = '"';
    public final static char COMMENT_CHAR = '#';

    public final static char T_LPAREN = 10;
    public final static char T_RPAREN = 11;
    public final static char T_LBRACKET = 12;
    public final static char T_RBRACKET = 13;
    public final static char T_LCURLY = 14;
    public final static char T_RCURLY = 15;

    public final static char T_COMMA = 30;
    public final static char T_DOT = 31;
    public final static char T_COLON = 32;
    public final static char T_TICK = 33;

    public final static char T_MINUS = 40;
    public final static char T_PLUS = 41;
    public final static char T_DIV = 42;
    public final static char T_MULT = 43;
    public final static char T_POW = 44;
    public final static char T_MOD = 45;
    public final static char T_AND = 46;
    public final static char T_OR = 47;
    public final static char T_NOT = 48;
    public final static char T_XOR = 49;

    public final static char T_SHL = 60;
    public final static char T_SHR = 61;
    public final static char T_BINAND = 62;
    public final static char T_BINOR = 63;
    public final static char T_BINXOR = 64;
    public final static char T_BINNOT = 65;

    public final static char T_EQ = 70;
    public final static char T_NE = 71;
    public final static char T_LT = 72;
    public final static char T_GT = 73;
    public final static char T_LE = 74;
    public final static char T_EQUAL = 70;
    public final static char T_GE = 75;

    public final static char T_ASSIGN = 90;
    public final static char T_ADDASSIGN = 91;
    public final static char T_SUBASSIGN = 92;
    public final static char T_MULTASSIGN = 93;
    public final static char T_DIVASSIGN = 94;

    public final static char T_IF = 100;
    public final static char T_THEN = 101;
    public final static char T_ELSE = 102;
    public final static char T_BEGIN = 103;
    public final static char T_END = 104;
    public final static char T_WHILE = 105;
    public final static char T_FOR = 106;
    public final static char T_IN = 107;
    public final static char T_TO = 108;
    public final static char T_DO = 109;
    public final static char T_LOOP = 110;
    public final static char T_BREAK = 111;
    public final static char T_CONTINUE = 112;
    public final static char T_RETURN = 113;
    public final static char T_CASE = 114;
    public final static char T_OF = 115;

    public final static char T_SUB = 120;

    public final static char T_LOCKED = 200;
    public final static char T_TIMED = 201;
    public final static char T_LOCAL = 202;
    public final static char T_CONST = 203;

    public final static char T_INCLUDE = 250;

    private Stack includes = null;
    private Stack includeIDs = null;
    private Tokenizer tok;
    private Object id;
    private KeywordTable kwt;

    public PASCLScanner( Reader r ) {
        this( r, null );
    }

    public PASCLScanner( Reader r, Object arg ) {
        includes = new Stack();
        includeIDs = new Stack();
        id = arg;
        tok = createTokenizer( r );
        kwt = new KeywordTable();
    }

    public void processInclude( Reader r, Object arg ) {
        includes.push( tok );
        includeIDs.push( id );
        id = arg;
        tok = createTokenizer( r );
    }

    public Object getID() {
        return id;
    }

    protected Tokenizer createTokenizer( Reader r ) {
        Tokenizer tok = new Tokenizer( r );
        tok.setEolIsSignificant( true );
        tok.setQuoteChar( QUOTE_CHAR );
        tok.setCommentChar( COMMENT_CHAR );
        tok.setSlashSlashComments( true );
        tok.setSlashStarComments( true );
        return tok;
    }   

    protected Token getToken() throws IOException {
        int t;

        while ( (t=tok.nextToken()) != Tokenizer.TT_EOF ) {
            switch ( t ) {
            case Tokenizer.TT_EOL:
                break;
            case Tokenizer.TT_INTEGER:
                return new IntegerToken( id, tok.getIntegerValue(), "",
                                         tok.getPosition(),
                                         tok.getRow(), tok.getColumn() );
            case Tokenizer.TT_REAL:
                return new RealToken( id, tok.getRealValue(), "",
                                      tok.getPosition(),
                                      tok.getRow(), tok.getColumn() );
            case Tokenizer.TT_IDENT:
                t = kwt.lookup( tok.getStringValue() );
                if ( t==ScriptScanner.T_UNDEF )
                    return new IdentToken( id, tok.getStringValue(),
                                           tok.getPosition(),
                                           tok.getRow(), tok.getColumn() );
                else
                    return new SimpleToken( id, t, tok.getStringValue(),
                                            tok.getPosition(),
                                            tok.getRow(), tok.getColumn() );
            case Tokenizer.TT_STRING:
                return new StringToken( id, tok.getStringValue(),
                                        tok.getPosition(),
                                        tok.getRow(), tok.getColumn() );
            default:
                String tval = String.valueOf( (char)t );
                int tt = tok.nextToken();
                int token;
                if ( tt==Tokenizer.TT_EOL
                     ||tt==Tokenizer.TT_INTEGER
                     ||tt==Tokenizer.TT_REAL
                     ||tt==Tokenizer.TT_IDENT
                     ||tt==Tokenizer.TT_STRING ) {
                    tok.pushBack();
                    token = kwt.lookup( tval );
                } else {
                    tval = tval+(char)tt;
                    token = kwt.lookup( tval );
                    if ( token==T_UNDEF ) {
                        tok.pushBack();
                        tval = String.valueOf( (char)t );
                        token = kwt.lookup( tval );
                    }
                }
                return new SimpleToken( id, token, tval, tok.getPosition(),
                                        tok.getRow(), tok.getColumn() );
            }
        }

        return Token.EOF;
    }

    public Token nextToken(){
        if ( tok==null )
            return Token.EOF;

        try {
            Token t = getToken();
            if ( t==Token.EOF ) {
                if ( includes.isEmpty() )
                    tok = null;
                else {
                    tok = (Tokenizer)includes.pop();
                    id = includeIDs.pop();
                    return nextToken();
                }
            }
            return t;
        } catch ( IOException e ) {
            return Token.EOF;
        }
    }

    public void scan() throws IOException {
        Token t;

        while ( (t=nextToken()) != Token.EOF ) {
            System.out.print( t.getRow()+"/"+t.getColumn()+" " );
            switch ( t.getID() ) {
            case T_REAL:
                System.out.println( "Floating point: "+t.getRealValue() );
                break;
            case T_INTEGER:
                System.out.println( "Integer: "+t.getIntValue() );
                break;
            case T_IDENT:
                System.out.println( "Symbol: "+t.getText() );
                break;
            case T_STRING:
                System.out.println( "String: "+t.getText() );
                break;
            default:
                if ( t.getID()==ScriptScanner.T_UNDEF )
                    System.out.println( "Unknown token: #"+t.getID()
                                        +" ("+t.getText()+")" );
                else
                    System.out.println( "Token: "+t.getText() );
                break;
            }
        }
    }

    static class KeywordTable {
        private Hashtable keywords;

        public KeywordTable() {
            keywords = new Hashtable();
            setupKeywordTable();
        }

        protected void put( String ident, int token ) {
            keywords.put( ident, new Integer( token ) );
        }

        protected void setupKeywordTable() {
            put( "if", T_IF );
            put( "then", T_THEN );
            put( "else", T_ELSE );
            put( "begin", T_BEGIN );
            put( "end", T_END );
            put( "while", T_WHILE );
            put( "loop", T_LOOP );
            put( "for", T_FOR );
            put( "in", T_IN );
            put( "to", T_TO );
            put( "do", T_DO );
            put( "case", T_CASE );
            put( "of", T_OF );

            put( "(", T_LPAREN );
            put( ")", T_RPAREN );
            put( "[", T_LBRACKET );
            put( "]", T_RBRACKET );
            put( "{", T_LCURLY );
            put( "}", T_RCURLY );
            put( ";", T_EOS );
            put( ",", T_COMMA );
            put( ".", T_DOT );
            put( ":", T_COLON );
            put( "'", T_TICK );

            put( "+", T_PLUS );
            put( "-", T_MINUS );
            put( "*", T_MULT );
            put( "/", T_DIV );
            put( "**", T_POW );
            put( "%", T_MOD );
            put( "mod", T_MOD );
            put( "shl", T_SHL );
            put( "shr", T_SHR );
            put( "&", T_BINAND );
            put( "|", T_BINOR );
            put( "^", T_BINXOR );
            put( "~", T_BINNOT );

            put( ":=", T_ASSIGN );
            put( "+=", T_ADDASSIGN );
            put( "-=", T_SUBASSIGN );
            put( "*=", T_MULTASSIGN );
            put( "/=", T_DIVASSIGN );

            put( "=", T_EQ );
            put( "<>", T_NE );
            put( ">", T_GT );
            put( "<", T_LT );
            put( "<=", T_LE );
            put( ">=", T_GE );
            put( "and", T_AND );
            put( "or", T_OR );
            put( "not", T_NOT );
            put( "xor", T_XOR );

            put( "break", T_BREAK );
            put( "continue", T_CONTINUE );

            put( "sub", T_SUB );
            put( "return", T_RETURN );

            put( "include", T_INCLUDE );

            put( "locked", T_LOCKED );
            put( "timed", T_TIMED );
            put( "local", T_LOCAL );
            put( "const", T_CONST );
        }

        public int lookup( String ident ) {
            Integer token = (Integer)keywords.get( ident.toLowerCase() );
            if ( token==null )
                return T_UNDEF;
            else
                return token.intValue();
        }
    }
}
