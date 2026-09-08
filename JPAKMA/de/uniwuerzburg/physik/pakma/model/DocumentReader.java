package de.uniwuerzburg.physik.pakma.model;

import java.util.*;
import java.io.*;
import java.awt.*;
import java.awt.geom.*;
import java.net.URL;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.util.xml.*;
import de.uniwuerzburg.physik.pakma.util.convert.*;

/**
 * DocumentReader
 *
 * @version $Revision: 1.7 $
 * @see Document
 * @see XMLConsumer
 */

public class DocumentReader implements XMLConsumer {
    private final static int _UNDEF = -2;
    private final static int _START = -1;
    private final static int _PROJECT = 0;
    private final static int _HEADER = 1;
    private final static int _ASSOC1 = 2;
    private final static int _ASSOC1_NAME = 3;
    private final static int _ASSOC1_ITEMS = 4;
    private final static int _ASSOC2 = 5;
    private final static int _ASSOC2_NAME = 6;
    private final static int _ASSOC2_ITEMS = 7;
    private final static int _KEY_VALUE = 8;
    private final static int _KEY = 9;
    private final static int _VALUE = 10;
    private final static int _PICTURE = 11;
    private final static int _URL = 12;
    private final static int _BINARY = 13;
    private final static int _DATA = 14;
    private final static int _CHECKSUM = 15;
    private final static int _POINT = 16;
    private final static int _POINT_X = 17;
    private final static int _POINT_Y = 18;

    private StateStack state;
    private Document doc;
    private XMLReader reader;
    private String key, value, url, data;
    private Point2D point;
    private WidgetModel wm;
    private ObjectFactory of;
    private boolean documentOk = false;

    public DocumentReader( Document doc ) {
        of = new ObjectFactory( doc );
        state = new StateStack();
        state.push( _START, "" );
        this.doc = doc;
    }

    protected WidgetModel createWidgetModel( Document doc ) {
        return new WidgetModel( doc );
    }

    protected void clearData() {
       key = value = url = data = null;
       point = null;
    }

    // ein echter W�rgaround: beim Lesen mit Encoding UTF-8 werden
    // einige Projekte, die vor der Umstellung auf UTF-8 gespeichert
    // wurden, Probleme. Hiermit kann man das erkennen ;-)
    public boolean isDocumentOk() {
        return documentOk;
    }
    
    public void xmlReader( XMLReader reader ) {
        this.reader = reader;
    }

    public void xmlElement( String tag ) {}

    public void xmlElementOpen( String tag ) {
        switch ( state.get() ) {
        case _START:
            if ( tag.equals( "pakma-project" ) )
                state.push( _PROJECT, tag );
            else
                state.push( _UNDEF, tag );
            break;
        case _PROJECT:
            if ( tag.equals( "assoc" ) )
                state.push( _ASSOC1, tag );
            else
                state.push( _HEADER, tag );
            break;
        case _ASSOC1:
            if ( tag.equals( "name" ) )
                state.push( _ASSOC1_NAME, tag );
            else if ( tag.equals( "items" ) )
                state.push( _ASSOC1_ITEMS, tag );
            else
                state.push( _UNDEF, tag );
            break;
        case _ASSOC1_ITEMS:
            if ( tag.equals( "assoc" ) ) {
                state.push( _ASSOC2, tag );
                wm = createWidgetModel( doc );
            } else
                state.push( _UNDEF, tag );
            break;
        case _ASSOC2:
            if ( tag.equals( "name" ) )
                state.push( _ASSOC2_NAME, tag );
            else if ( tag.equals( "items" ) )
                state.push( _ASSOC2_ITEMS, tag );
            else
                state.push( _UNDEF, tag );
            break;
        case _ASSOC2_ITEMS:
            if ( tag.equals( "picture" ) )
                state.push( _PICTURE, tag );
            else if ( tag.equals( "point" ) )
                state.push( _POINT, tag );
            else
                state.push( _KEY_VALUE, tag );
            break;
        case _KEY_VALUE:
            if ( tag.equals( "key" ) )
                state.push( _KEY, tag );
            else if ( tag.equals( "value" ) )
                state.push( _VALUE, tag );
            else
                state.push( _UNDEF, tag );
            break;
        case _PICTURE:
            if ( tag.equals( "key" ) )
                state.push( _KEY, tag );
            else if ( tag.equals( "binary" ) )
                state.push( _BINARY, tag );
            else if ( tag.equals( "url" ) )
                state.push( _URL, tag );
            else
                state.push( _UNDEF, tag );
            break;
        case _POINT:
            if ( tag.equals( "key" ) )
                state.push( _KEY, tag );
            else if ( tag.equals( "x" ) )
                state.push( _POINT_X, tag );
            else if ( tag.equals( "y" ) )
                state.push( _POINT_Y, tag );
            else
                state.push( _UNDEF, tag );
            break;
        case _BINARY:
            if ( tag.equals( "data" ) )
                state.push( _DATA, tag );
            else if ( tag.equals( "checksum" ) )
                state.push( _CHECKSUM, tag );
            else
                state.push( _UNDEF, tag );
            break;
        case _UNDEF:
        default:
            errmsg( "Unknown element: <"+tag+">" );
            state.push( _UNDEF, tag );
            break;
        }
    }

    public void xmlElementClose( String tag ) {
        String opentag = state.getTag();

        if ( !opentag.equals( tag ) )
            errmsg( "Element mismatch: </"+tag
                    +"> doesn't match <"+opentag+">" );
        else {
            boolean clear = true;
            switch ( state.get() ) {
            case _KEY_VALUE:
                Object o = of.createObject( tag, value );
                if ( wm!=null && o!=null )
                    wm.put( key, o );
                break;
            case _PICTURE:
                if ( url!=null )
                    System.out.println( ">> "+tag+":"+key+"="+url );
                else
                    System.out.println( ">> "+tag+":"+key+"="+data );
                break;
            case _POINT:
                if ( wm!=null && point!=null )
                    wm.put( key, point );
                break;
            case _ASSOC2:
                if ( wm!=null && wm.getName()!=null )
                    doc.put( wm );
                wm = null;
                break;
            case _ASSOC1:
                break;
            case _PROJECT:
                documentOk = true;
                break;
            default:
                clear = false;
                break;
            }
            if ( wm!=null && key!=null ) {
                String group = state.getAttribute( DocumentWriter.ATTR_GROUP );
                if ( group!=null )
                    wm.assignGroup( key, group );
            }
            if ( clear )
                clearData();
        }
        state.pop();
    }

    public void xmlAttribute( String name, String value ) {
        state.putAttribute( name, value );
    }

    public void xmlText( String text ) {
        switch ( state.get() ) {
        case _KEY:
            key = text;
            break;
        case _HEADER:
        case _VALUE:
        case _CHECKSUM:
            value = text;
            break;
        case _URL:
            url = text;
            break;
        case _ASSOC1_NAME:
        case _ASSOC2_NAME:
            if ( wm!=null )
                wm.setName( text );
            break;
        case _DATA:
            data = (data!=null)?data+text:text;
            break;
        case _POINT_X:
            if ( point==null )
                point = new Point2D.Double();
            try {
                point.setLocation( (new Double( text )).doubleValue(),
                                   point.getY() );
            } catch ( Exception e_x ) {
                errmsg( "Invalid x coordinate: "+text );
            }
            break;
        case _POINT_Y:
            if ( point==null )
                point = new Point2D.Double();
            try {
                point.setLocation( point.getX(),
                                   (new Double( text )).doubleValue() );
            } catch ( Exception e_y ) {
                errmsg( "Invalid y coordinate: "+text );
            }
            break;
        default:
            errmsg( "Unexpected CDATA: '"+text+"'" );
            break;
        }
    }

    protected void errmsg( String msg ) {
        EventLog.out.put( EventLog.ERROR, this, "Line "+reader.getLineNumber()+": " + msg );
    }

    private class StateStack {
        private Stack state;

        public StateStack() {
            state = new Stack();
        }

        public boolean empty() {
            return state.empty();
        }

        public void push( int no, String name ) {
            state.push( new State( no, name ) );
        }

        public int get() throws EmptyStackException {
            return ((State)state.peek()).getState();
        }

        public String getTag() throws EmptyStackException {
            return ((State)state.peek()).getTag();
        }

        public void putAttribute( String key, String value ) {
            if ( !state.empty() )
                ((State)state.peek()).putAttr( key, value );
        }

        public String getAttribute( String key ) {
            return ((State)state.peek()).getAttr( key );
        }

        public int pop() throws EmptyStackException {
            return ((State)state.pop()).getState();
        }

        protected class State {
            public int state;
            private String tag;
            private Hashtable attr;

            public State( int state, String tag ) {
                this.state = state;
                this.tag = tag;
                this.attr = null;
            }

            public void putAttr( String key, String value ) {
                if ( attr==null )
                    attr = new Hashtable();
                attr.put( key, value );
            }

            public int getState() {
                return state;
            }

            public String getTag() {
                return tag;
            }

            public String getAttr( String key ) {
                return attr==null?null:(String)attr.get( key );
            }

            public Iterator getIterator() {
                return new EnumIterator( attr.keys() );
            }
        }
    }
}

class ObjectFactory {
    private Document doc;

    public ObjectFactory( Document doc ) {
        this.doc = doc;
    }

    public Object createObject( String tag, String data ) {
        // das ist jetzt nur mal so ein Schnellschu�!
        Object o;

        if ( DocumentWriter.TAG_INTEGER.equals( tag ) )
            try {
                o = new Integer( data );
            } catch ( Exception e ) {
                o = null;
            }
        else if ( DocumentWriter.TAG_DOUBLE.equals( tag ) )
            try {
                o = new Double( data );
            } catch ( Exception e ) {
                o = null;
            }
        else if ( DocumentWriter.TAG_STRING.equals( tag ) )
            o = data;
        else if ( DocumentWriter.TAG_COLOR.equals( tag ) ) {
            try {
                // komischerweise kommt decode() nicht mit "#<hex>"
                // zurecht, obwohl in der Doku so angegeben?!?
                o = new Color( Integer.decode( data ).intValue(), true );
            } catch ( NumberFormatException nfe ) {
                o = Color.black;
                EventLog.out.put( EventLog.WARN, this,
                                  "Not a valid RGB value: "+data );
            }
            // einfacher, aber erzeugt nur Farben ohne Alphakanal:
            // o = Color.decode( data );
        } else if ( DocumentWriter.TAG_URL.equals( tag ) ) {
            try {
                if ( doc.getContext()!=null )
                    o = new URL( doc.getContext(), data );
                else
                    o = new URL( data );
            } catch ( Exception e ) {
                o = null;
                EventLog.out.put( EventLog.WARN, this, e );
            }
        } else if ( DocumentWriter.TAG_OBJECT.equals( tag ) ) {
            BASE64Decoder dec = new BASE64Decoder();
            try {
                byte[] bin = dec.decodeBuffer( data );
                ByteArrayInputStream in = new ByteArrayInputStream( bin );
                try {
                    ObjectInputStream stream = new ObjectInputStream( in );
                    o = stream.readObject();
                    in.close();
                } catch ( Exception e1 ) {
                    o = null;
                    EventLog.out.put( EventLog.WARN, this, e1 );
                }
            } catch ( IOException e2 ) {
                o = null;
                EventLog.out.put( EventLog.WARN, this, e2 );
            }
            if ( o!=null )
                System.out.println( "Class: "+o.getClass().getName() );
            else
                System.out.println( "Class: null" );
        } else {
            o = null;
            EventLog.out.put( EventLog.WARN, this,
                              "Unhandled object class: "+tag );
        }

        return o;
    }
}
