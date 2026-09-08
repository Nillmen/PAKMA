package de.uniwuerzburg.physik.pakma.util;

import java.io.BufferedReader;
import java.io.FileInputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.util.Hashtable;
import java.util.Iterator;
import java.util.Locale;
import java.util.MissingResourceException;

import de.uniwuerzburg.physik.pakma.util.xml.*;


public class LocalizedStrings {
    protected static Hashtable strings = null;
    protected static String language = null;
    protected static String path = null;

    public LocalizedStrings() {
    }

    public LocalizedStrings( String path ) {
        this( path, null );
    }

    public LocalizedStrings( String path, String language ) {
        LocalizedStrings.language = null;
        LocalizedStrings.path = path;
        loadLanguage( language );
    }

    public static String get( String key ) {
        if ( strings==null )
            new LocalizedStrings( null );
        String value = (String)strings.get( key ) ;
        return value==null?key:value;
    }

    protected void read( InputStream is, String lang ) {
        LocStringReader lsr = new LocStringReader( lang );
        InputStreamReader isr = null;
        try {
            isr = new InputStreamReader( is, "UTF-8" );
        } catch ( Exception e ) {
            isr = new InputStreamReader( is );
        }
        Reader rd = new BufferedReader( isr );
        XMLReader xr = new XMLReader( rd, lsr );

        xr.scan();
    }

    protected void loadLanguage( String lang ) {
        Hashtable backup = strings;
        strings = new Hashtable();

        if ( lang==null ) {
            try {
                lang = Locale.getDefault().getISO3Language();
            } catch ( MissingResourceException e ) {
                EventLog.out.put( EventLog.WARN, this, e.getMessage() );
                return;
            }
        }

        if ( path==null )
            path = "lang/default.res";

        try {
            InputStream is = getClass().getResourceAsStream( "/"+path );
            if ( is==null )
                is = new FileInputStream( path );
            read( is, lang );
            language = lang;
            EventLog.out.put( EventLog.DEBUG, this,
                              "Loading language resources '"
                              +lang+"' from '"+path+"'" );
        } catch ( Exception e ) {
            if ( backup!=null )
                strings = backup;
            EventLog.out.put( EventLog.WARN, this,
                              "Failed to load language resources '"
                              +lang+"' from '"+path+"' ("+e.getMessage()+")" );
        }
    }

    public void setLanguage( String lang ) {
        if ( !lang.equals( language ) )
            loadLanguage( lang );
    }

    public String getLanguage() {
        return language;
    }

    public Iterator getIterator() {
        if ( strings!=null )
            return new EnumIterator( strings.keys() );
        else
            return null;
    }

    private class LocStringReader implements XMLConsumer {
        private final static boolean DEBUG = false;
        private final static int _START = 0;
        private final static int _ROOT  = 1;
        private final static int _BASE  = 2;
        private final static int _ITEM  = 3;
        private final static int _KEY   = 4;
        private final static int _TEXT  = 5;
        
        private String lang, key, value, basekey;
        private String baselang = null;
        private String textlang = null;
        private int state, count;

        public LocStringReader( String lang ) {
            this.lang = lang;
            count = 0;
            state = _START;
        }

        public int getCount() {
            return count;
        }

        protected void addEntry( String key, String value ) {
            if ( key==null || value==null )
                return;
            if ( strings.put( key, value ) == null )
                ++count;
        }

        public void xmlReader( XMLReader reader ) {
        }

        public void xmlElement( String name ) {
        }

        public void xmlElementOpen( String name ) {
            switch ( state ) {
                case _START:
                    if ( name.equals( "localized-strings" ) )
                        state = _ROOT;
                    break;
                case _ROOT:
                    if ( name.equals( "item" ) )
                        state = _ITEM;
                    else if ( name.equals( "base" ) )
                        state = _BASE;
                        break;
                case _ITEM:
                    if ( name.equals( "key" ) ) {
                        key = value = null;
                        state = _KEY;
                    } else if ( name.equals( "text" ) ) {
                        textlang = null;
                        state = _TEXT;
                    }
                    break;
            }
        }

        public void xmlElementClose( String name ) {
            switch ( state ) {
                case _KEY:
                    state = _ITEM;
                    break;
                case _TEXT:
                    if ( lang.equals( textlang ) ) {
                        if ( DEBUG )
                            System.out.println( "**** "+key+" = "+value );
                        addEntry( key, value );
                    } else if ( baselang!=null && !strings.containsKey( key ) ) {
                        if ( baselang.equals( textlang ) ) {
                            if ( DEBUG )
                                System.out.println( "+++ "+key+" = "+value );
                            addEntry( key, value );
                        }
                    }
                    state = _ITEM;
                    break;
                case _ITEM:
                    state = _ROOT;
                    break;
                case _ROOT:
                    state = _START;
                    break;
                case _BASE:
                    if ( !lang.equals( basekey ) )
                        baselang = null;
                    state = _ROOT;
                    break;
            }
        }

        public void xmlAttribute( String name, String value ) {
            switch ( state ) {
                case _TEXT:
                    if ( "lang".equals( name ) )
                        textlang = value;
                    break;
                case _BASE:
                    if ( "lang".equals( name ) )
                        basekey = value;
                    else if ( "on".equals( name ) )
                        baselang = value;
                    break;
            }
        }

        public void xmlText( String text ) {
            switch ( state ) {
                case _KEY:
                    key = text;
                    break;
                case _TEXT:
                    value = text;
                    break;
            }
        }
    }
}
