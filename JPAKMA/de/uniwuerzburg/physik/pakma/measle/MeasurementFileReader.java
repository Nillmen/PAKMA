package de.uniwuerzburg.physik.pakma.measle;

import java.util.*;
import java.io.*;
import java.net.URL;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.util.xml.*;

/**
 * MeasurementFileReader
 *
 * @version $Revision: 1.6 $
 **/

public class MeasurementFileReader implements XMLConsumer {
    private final static int _START = 0;
    private final static int _ROOT = 1;
    private final static int _HEADER = 2;
    private final static int _HDR_INFO = 3;
    private final static int _HDR_TIMEBASE = 4;
    private final static int _HDR_SOURCE = 5;
    private final static int _DATA = 6;
    private final static int _ITEM = 7;
    private final static int _ITEM_INT = 8;
    private final static int _ITEM_REAL = 9;
    private final static int _ITEM_PATTERN = 10;

    private int state;
    private XMLReader reader;

    private Hashtable infos;
    private Hashtable channels;
    private Vector chlist;
    private Properties properties = null;
    private String idx, name, unit, value, key, time, source;
    private String infoKey, infoValue;

    public MeasurementFileReader( URL url ) {
        try {
            InputStream is = url.openStream();
            setInputStream( is );
        } catch ( Exception e ) {
            setInputStream( null );
        }
    }

    public MeasurementFileReader( InputStream stream ) {
        setInputStream( stream );
    }

    public MeasurementFileReader( Reader rd ) {
        setReader( rd );
    }
    
    protected boolean setInputStream( InputStream is ) {
        if ( is!=null ) {
            Reader rd = new BufferedReader( new InputStreamReader( is ) );
            return setReader( rd );
        }
        return false;
    }

    protected boolean setReader( Reader rd ) {
        state = _START;
        infos = new Hashtable();
        channels = new Hashtable();
        chlist = new Vector();
        if ( rd!=null ) {
            reader = new XMLReader( rd, this );
            return true;
        }
        return false;
    }
    
    public Channel[] read() {
        if ( reader!=null ) {
            reader.scan();
            return getChannelsArray();
        } else
            return null;
    }

    public String getProperty( String key ) {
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

    public void xmlReader( XMLReader reader ) {
        this.reader = reader;
    }

    public void xmlElement( String tag ) {
    }

    public void xmlElementOpen( String tag ) {
        switch ( state ) {
        case _START:
            if ( "pakma-measurement".equals( tag ) )
                state = _ROOT;
            break;
        case _ROOT:
            if ( "header".equals( tag ) )
                state = _HEADER;
            else if ( "data".equals( tag ) )
                state = _DATA;
            break;
        case _HEADER:
            if ( "info".equals( tag ) ) {
                state = _HDR_INFO;
                infoKey = infoValue = null;
            } else if ( "timebase".equals( tag ) )
                state = _HDR_TIMEBASE;
            else if ( "source".equals( tag ) )
                state = _HDR_SOURCE;
            break;
        case _DATA:
            if ( "item".equals( tag ) )
                state = _ITEM;
            break;
        case _ITEM:
            if ( "int".equals( tag ) )
                state = _ITEM_INT;
            else if ( "real".equals( tag ) )
                state = _ITEM_REAL;
            else if ( "pattern".equals( tag ) )
                state = _ITEM_PATTERN;
            break;
        default:
            errmsg( "Unknown tag: <"+tag+">" );
            break;
        }
    }

    public void xmlElementClose( String tag ) {
        switch ( state ) {
        case _ROOT:
            if ( tag.equals( "pakma-measurement" ) )
                state = _START;
            break;
        case _HEADER:
            if ( tag.equals( "header" ) ) {
                state = _ROOT;
            }
            break;
        case _HDR_SOURCE:
            if ( "source".equals( tag ) ) {
                state = _HEADER;
                if ( idx!=null && name!=null ) {
                    Object o = channels.get( idx );
                    if ( o==null ) {
                        Channel c = new Channel( name );
                        chlist.add( c );
                        channels.put( idx, c );
                    } else
                        errmsg( "duplicate channel source (id='"+idx+"')" );
                }
            }
            break;
        case _HDR_TIMEBASE:
            if ( "timebase".equals( tag ) ) {
                if ( value!=null ) {
                    setProperty( MeasurementFileWriter.PROP_TIMEBASE, value );
                }
                state = _HEADER;
            }
            break;
        case _HDR_INFO:
            if ( "info".equals( tag ) ) {
                state = _HEADER;
                if ( infoKey!=null && infoValue!=null ) {
                    setProperty( "info."+infoKey, infoValue );
                    infoKey = infoValue = null;
                }
            }
            break;
        case _DATA:
            if ( "data".equals( tag ) )
                state = _ROOT;
            break;
        case _ITEM:
            if ( "item".equals( tag ) )
                state = _DATA;
            break;
        case _ITEM_REAL:
            if ( source!=null && value!=null ) {
                Channel c = (Channel)channels.get( source );
                if ( c!=null ) {
                    Object o;
                    try {
                        o = Double.valueOf( value );
                    } catch ( Exception eReal ) {
                        o = new Double( 0.0 );
                    }
                    c.addValue( o );
                }
            }
            state = _ITEM;
            break;
        case _ITEM_INT:
            if ( source!=null && value!=null ) {
                Channel c = (Channel)channels.get( source );
                if ( c!=null ) {
                    Object o;
                    try {
                        o = Integer.valueOf( value );
                    } catch ( Exception eInt ) {
                        o = new Integer( 0 );
                    }
                    c.addValue( o );
                }
            }
            state = _ITEM;
            break;
        case _ITEM_PATTERN:
            if ( source!=null && value!=null ) {
                Channel c = (Channel)channels.get( source );
                if ( c!=null )
                    c.addValue( patternToInt( value ) );
            }
            state = _ITEM;
            break;
        default:
            errmsg( "Unknown closing tag: </"+tag+">" );
            break;
        }
        clearAttributes();
    }

    public void xmlAttribute( String attrKey, String attrValue ) {
        switch ( state ) {
        case _HEADER:
            break;
        case _HDR_SOURCE:
            if ( "idx".equals( attrKey ) )
                idx = attrValue;
            else if ( "name".equals( attrKey ) )
                name = attrValue;
            else if ( "unit".equals( attrKey ) )
                unit = attrValue;
            break;
        case _HDR_INFO:
            if ( "key".equals( attrKey ) )
                infoKey = attrValue;
            else if ( "value".equals( attrKey ) )
                infoValue = attrValue;
            break;
        case _HDR_TIMEBASE:
            if ( "value".equals( attrKey ) )
                value = attrValue;
            break;
        case _ITEM:
            if ( "time".equals( attrKey ) )
                time = attrValue;
            break;
        case _ITEM_INT:
        case _ITEM_REAL:
        case _ITEM_PATTERN:
            if ( "source".equals( attrKey ) )
                source = attrValue;
            else if ( "value".equals( attrKey ) )
                value = attrValue;
            break;
        default:
//             System.out.println( "attr:"+attrKey+"="+attrValue );
            break;
        }
    }

    public void xmlText( String text ) {
        errmsg( "Unexpected CDATA: '"+text+"'" );
    }

    protected void clearAttributes() {
        idx = name = unit = value = key = time = source = null;
    }

    public Channel[] getChannelsArray() {
        Channel ch[] = new Channel[chlist.size()];
        for ( int i=0; i<ch.length; i++ )
            ch[i] = (Channel)chlist.get( i );
        return ch;
    }

    public Hashtable getChannels() {
        return channels;
    }

    protected Integer patternToInt( String pattern ) {
        try {
            return Integer.valueOf( pattern, 2 );
        } catch ( Exception e ) {
            return new Integer( 0 );
        }
    }

    protected void errmsg( String msg ) {
        EventLog.out.put( 0, this, "Line "+reader.getLineNumber()+": " + msg );
    }
}
