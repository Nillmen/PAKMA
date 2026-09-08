package de.uniwuerzburg.physik.pakma.gui;

import java.awt.Color;
import java.awt.Container;
import java.awt.Cursor;
import java.awt.Dimension;
import java.awt.Frame;
import java.awt.Graphics;
import java.awt.Image;
import java.awt.Point;
import java.awt.Toolkit;
import java.awt.image.BufferedImage;

import java.util.Hashtable;
import java.util.Properties;
import java.util.StringTokenizer;
import java.util.Vector;

import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.net.URL;
import java.util.jar.*;

import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.measle.*;

/**
 *
 * @version $Revision: 1.30 $
 **/

public abstract class Application {
    public final static boolean DEBUG_APPLET = false;
    private static Application app = null;
    private static Container pane = null;
    private static Frame frame = null;
    private Document doc;
    private String[] args;
    private Properties parsedArgs = new Properties();
    private static Hashtable attributes = new Hashtable();
    private static Vector attribListeners = new Vector();
    private static String version = null;

    public Application( String[] args, Container pane ) {
        if ( Application.DEBUG_APPLET )
            System.err.println( "Constructor Application called" );
        if ( app==null ) {
            app = this;
        } else if ( Application.DEBUG_APPLET )
            System.err.println( "app already set!" );

        // EventLogger einrichten
        EventLog.getInstance().setPriorityThreshold(
                                             getDefaultEventLogPriority() );
        try {
            String user = System.getProperty( "user.name", "User" );
            EventLog.getInstance().put( EventLog.MSG, this,
                                        "Hello "+user+
                                        ", hope you're doing fine" );
        } catch ( Exception e ) {
            EventLog.getInstance().put( EventLog.MSG, this,
                                        "Application started" );
        }
        this.args = args==null?new String[0]:args;
        Application.pane = pane;
        attributes = new Hashtable();
    }

    public Application( Container pane ) {
        this( null, pane );
    }

    public Application( String[] args ) {
        this( args, null );
    }

    public Application() {
        this( null, null );
    }

    protected void finalize() throws Throwable {
        try {
            EventLog.getInstance().put( EventLog.MSG, this,
                                        "Application stopped" );
        } catch ( Exception e ) {
        }
        if ( Application.DEBUG_APPLET )
            System.err.println( "Application.finalize() called" );
    }

    public static Application getApplication() {
        return app;
    }

    public static boolean isApplet() {
        return pane!=null;
    }

    public void setTitle( String title ) {
    }

    public static URL getResource( String name ) {
        if ( app==null ) {
            if ( Application.DEBUG_APPLET )
                System.err.println( "Application:app == null" );
            return null;
        }

        URL url = app.getClass().getResource( "/"+name );
        if ( url==null )
            try {
                File f = new File( name );
                if ( f.exists() )
                    url = f.toURL();
            } catch ( Exception e ) {
                url = null;
            }
        return url;
    }

    public static InputStream getResourceAsStream( String filename )
        throws IOException {
        URL url = getResource( filename );
        if ( url==null )
            throw new IOException( "Resource not found: "+filename );
        return url.openStream();
    }

    public Document getDocument() {
        if ( doc==null )
            doc = createDocument();
        return doc;
    }

    protected String[] getArgs() {
        return args;
    }

    public Properties getParams() {
        return parsedArgs;
    }

    public String getParam( String key ) {
        return parsedArgs.getProperty( key );
    }

    public String getParam( String key, String defaultValue ) {
        return parsedArgs.getProperty( key, defaultValue );
    }

    public static void setAttribute( String key, Object value ) {
        if ( value==null )
            attributes.remove( key );
        else
            attributes.put( key, value );
        notifyAttribListeners( key );
    }

    public static Object getAttribute( String key ) {
        return getAttribute( key, null );
    }

    public static Object getAttribute( String key, Object defaultValue ) {
        Object o = attributes.get( key );
        return o!=null?o:defaultValue;
    }

    public static void addAttributeListener( AttributeListener listener ) {
        if ( attribListeners.contains( listener ) )
            return;
        attribListeners.add( listener );
    }

    public static void removeAttributeListener( AttributeListener listener ) {
        attribListeners.remove( listener );
    }

    private static void notifyAttribListeners( String key ) {
        for ( int i=0; i<attribListeners.size(); i++ )
            ((AttributeListener)attribListeners.get( i )).attributeChanged( key );
    }

    private static int javaVersion = -1;
    
    /**
     * liefert die Java-Version, unter der das Programm l�uft, kodiert in der
     * folgenden Form:
     *   majorVersion*1000 + minorVersion*100 + subVersion*10 + releaseVersion
     * also zum Beispiel f�r v1.4.1_1 kommt dabei heraus:
     *   1 * 1000 + 4 * 100 + 1 * 10 + 1 = 1411
     **/
    public static int getJavaVersion() {
        if ( javaVersion<0 )
            javaVersion = calcJavaVersion();
        return javaVersion;
    }

    protected static int calcJavaVersion() {
        String s, v = System.getProperty( "java.version" );
        StringTokenizer st = new StringTokenizer( v, "._" );
        int n = 0, mult = 1000;
        while ( true ) {
            try {
                s = st.nextToken();
                n += Integer.parseInt( s )*mult;
            } catch( Exception e ) {
                break;
            }
            if ( mult==1 )
                break;
            mult /= 10;
        }
        return n;
    }

    public Container getPane() {
        return pane;
    }

    public Frame getFrame() {
        return frame;
    }

    protected Frame setFrame( Frame f ) {
        return frame = f;
    }

    public void setFrameSize( Dimension size ) {
        if ( frame!=null )
            frame.setSize( size );
    }

    public Dimension getFrameSize() {
        return frame!=null?frame.getSize():null;
    }

    public void setFrameTitle( String title ) {
        if ( frame!=null )
            frame.setTitle( title );
    }

    public final static String LT( String text ) {
        return LocalizedStrings.get( text );
    }

    public static boolean isMac() {
        return System.getProperty( "mrj.version" )!=null;
    }
    
    public static Manifest getManifest() {
        try {
            InputStream is = Application.getResourceAsStream( "META-INF/MANIFEST.MF" );
            return new Manifest( is );
        } catch ( Exception e ) {
            return null;
        }
    }
    
    public static String getVersion() {
        if ( version==null ) {
            Package pkg = WidgetFactory.getInstance().getClass().getPackage();
            String ver = pkg.getImplementationVersion();
            version = ver==null?"?.?":ver;
			version = ver==null?"1.38.9":ver;
        }
        return version;
    }
    
    private static Cursor emptyCursor = null;

    public static synchronized Cursor createEmptyCursor() {
        if ( emptyCursor==null ) {
            Toolkit tk = Toolkit.getDefaultToolkit();
            Cursor c = null;
            try {
                Dimension d = tk.getBestCursorSize( 1, 1 );
                Image i = new BufferedImage( d.width, d.height,
                                             BufferedImage.TYPE_INT_ARGB );
                Graphics g = i.getGraphics();
                g.setColor( new Color( 255, 255, 255, 0 ) );
                g.fillRect( 0, 0, d.width, d.height );
                c = tk.createCustomCursor( i, new Point( 0, 0 ),
                                           "NULL_CURSOR" );
            } catch ( Exception e ) {
                EventLog.out.put( EventLog.WARN, "Application",
                                  "Can't create empty cursor" );
            }
            emptyCursor = c;
        }
        return emptyCursor;
    }

    protected int getDefaultEventLogPriority() {
        return 0;
    }

    public static BufferedMeasleManager getMeasleManager() {
        Application app = Application.getApplication();
        BufferedMeasleManager mm = (BufferedMeasleManager)Application.getAttribute( "measle" );
        if ( mm==null ) {
            mm = new BufferedMeasleManager( app.getDocument() );
            Application.setAttribute( "measle", mm );
        }
        return mm;
    }    

    abstract protected void setup();
    abstract protected Document createDocument();
}
