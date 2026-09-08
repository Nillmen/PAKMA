package de.uniwuerzburg.physik.pakma.util.xml;

import java.io.*;
import de.uniwuerzburg.physik.pakma.util.io.*;


/**
 * XMLReader
 *
 * @version $Revision: 1.9 $
 */

public class XMLReader {
    protected XMLConsumer consumer;
    protected CharReader rd;
    private int state = 0;
    
    public XMLReader( Reader rd, XMLConsumer consumer ) {
	this.consumer = consumer;
        this.rd = new CharReader( rd );
        consumer.xmlReader( this );
    }
    
    protected boolean isSpace( int ch ) {
        return ch<=32;
    }

    public int getLineNumber() {
        return rd.getLineNumber();
    }

    public void stop() {
        state = -1;
    }

    public void scan() {
        int ch;
        int next=0, code=0;
        String tag = "";
        StringBuffer token = new StringBuffer();
        StringBuffer attr = null;
        state = 0;

        while ( (ch=rd.read()) != CharReader.EOF ) {
            //System.out.println( "state="+state+" char="+((char)ch) );
            switch ( state ) {
            case -1:
                // Notausstieg
                return;
            case 0:
                // Startzustand
                if (ch=='<')
                    next = 10;
                break;
            case 1:
                // au�erhalb eines Elements
                if (ch=='<')
                    next = 10;
                else if (!isSpace( ch )) {
                    rd.unread( ch );
                    token = new StringBuffer();
                    next = 2;
                }
                break;
            case 2:
                // CDATA au�erhalb eines Elements
                if (ch=='<') {
                    next = 10;
                    consumer.xmlText( token.toString() );
//                  } else if (isSpace( ch )) {
//                      rd.unread( ch );
//                      next = 3;
                } else if ( ch=='&' ) {
                    next = 4;
                } else if ( ch=='\\' ) {
                    token.append( (char)rd.read() );
                } else
                    token.append( (char)ch );
                break;
//              case 3:
//                  // Leerraum in CDATA au�erhalb eines Elements
//                  if (ch=='<') {
//                      rd.unread( ch );
//                      next = 2;
//                  } else if (!isSpace( ch )) {
//                      rd.unread( ch );
//                      token.append( ' ' );
//                      next = 2;
//                  }
//                  break;
            case 4:
                // Unicode &#XXX; -> # erwartet
                if (ch=='#')
                    next = 5;
                else {
                    // alles andere wird nicht behandelt
                    token.append( '&' );
                    rd.unread( ch );
                    next = 2;
                }
                break;
            case 5:
                // Unicode &#XXX; -> Code oder ; erwartet
                if (ch==';') {
                    if (code!=0) {
                        token.append( (char)code );
                        code = 0;
                    }
                    next = 2;
                } else if (ch<'0' || ch>'9') {
                    next = 2;
                } else {
                    code = code*10 + (ch-'0')%10;
                }
                break;
            case 10:
                // Beginn eines Elements
                if (ch=='?' || ch=='!')
                    next = 20;
                else if (ch=='/')
                    next = 35;
                else {
                    rd.unread( ch );
                    next = 30;
                }
                break;
            case 20:
                // Rest des Elements skippen
                if (ch=='>')
                    next = 1;
                else if (ch=='"')
                    next = 21;
                else if (ch=='\'')
                    next = 22;
                break;
            case 21:
                // CDATA skippen
                if (ch=='"')
                    next = 20;
                break;
            case 22:
                // CDATA skippen
                if (ch=='\'')
                    next = 20;
                break;
            case 30:
                // Leerraum vor Element-Name
                if (!isSpace( ch )) {
                    next = 31;
                    rd.unread( ch );
                    token = new StringBuffer();
                }
                break;
            case 31:
                // Name des Elements
                if (ch=='/')
                    next = 32;
                else if (ch=='>')
                    next = 1;
                else if (isSpace( ch ))
                    next = 40;
                else
                    token.append( (char)ch );
                if ( next!=state )
                    consumer.xmlElementOpen( tag = token.toString() );
                break;
            case 32:
                // Single-Element (richtige Bezeichnung!?!?)
                if (ch=='>') {
                    next = 1;
                    consumer.xmlElement( tag );
                    consumer.xmlElementClose( tag );
                } else if (!isSpace( ch )) {
                    next = 1;
                    rd.unread( ch );
                }
                break;
            case 35:
                // Leerraum vor Name des closing Tag
                if (ch=='>')
                    next = 1;
                else if (!isSpace( ch )) {
                    token = new StringBuffer();
                    rd.unread( ch );
                    next = 36;
                }
                break;
            case 36:
                // Name des closing Tags
                if (ch=='>' || isSpace( ch ))
                    next = 1;
                else
                    token.append( (char)ch );
                if (state!=next)
                    consumer.xmlElementClose( token.toString() );
                break;
            case 40:
                // Leerraum vor Attributen
                if (ch=='>')
                    next = 1;
                else if (ch=='/')
                    next = 32;
                else if (!isSpace( ch )) {
                    token = new StringBuffer();
                    rd.unread( ch );
                    next = 41;
                }
                break;
            case 41:
                // Name des Attributs
                if (ch=='/')
                    next = 32;
                else if (ch=='>')
                    next = 1;
                else if (ch=='=')
                    next = 50;
                else if (isSpace( ch ))
                    next = 42;
                else
                    token.append( (char)ch );
                if (state!=next) {
                    attr = token;
                    token = new StringBuffer();
                }
                break;
            case 42:
                // Leerzeichen nach Attribut-Name
                if (ch=='=')
                    next = 50;
                break;
            case 50:
                // Leerzeichen vor Attribut-Wert
                if (ch=='"')
                    next = 51;
                else if (ch=='\'')
                    next = 52;
                break;
            case 51:
                // Attribut-Wert
                if (ch=='"')
                    next = 40;
                else
                    token.append( (char)ch );
                if (state!=next)
                    consumer.xmlAttribute( attr.toString(), token.toString() );
                break;
            case 52:
                // Attribut-Wert
                if (ch=='\'')
                    next = 40;
                else
                    token.append( (char)ch );
                if (state!=next)
                    consumer.xmlAttribute( attr.toString(), token.toString() );
                break;
            default:
                // darf nie passieren: ein undefinierter Zustand!
                next = 0;
            }
            state = next;
        }
    }    
}
