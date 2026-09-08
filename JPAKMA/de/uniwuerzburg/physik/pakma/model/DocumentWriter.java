package de.uniwuerzburg.physik.pakma.model;

import java.util.*;
import java.io.*;
import java.text.*;
import java.awt.*;
import java.awt.geom.*;
import java.net.URL;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.util.xml.*;
import de.uniwuerzburg.physik.pakma.util.convert.*;
import de.uniwuerzburg.physik.pakma.gui.Application;

/**
 * DocumentWriter
 *
 * @version $Revision: 1.9 $
 * @see Document
 */

public class DocumentWriter {
    public final static String TAG_STRING = "string";
    public final static String TAG_INTEGER = "integer";
    public final static String TAG_DOUBLE = "double";
    public final static String TAG_COLOR = "color";
    public final static String TAG_URL = "url";
    public final static String TAG_PICTURE = "picture";
    public final static String TAG_OBJECT = "object";
    public final static String TAG_POINT = "point";
    public final static String TAG_VECTOR = "vector";
    public final static String ATTR_GROUP = "group";

    private Document doc;
    private XMLWriter out;

    public DocumentWriter( Document doc, XMLWriter writer ) {
        this.doc = doc;
        this.out = writer;
    }

    protected void writeElement( String tag, String text ) {
        if ( text!=null )
            out.xmlElement( tag, text );
    }

    protected void openModelAttribute( Model model, String key, String tag ) {
        out.xmlElementOpen( tag );
        String attr = model.getGroupName( key );
        if ( attr!=null )
            out.xmlAttribute( ATTR_GROUP, attr );
    }

    protected void closeModelAttribute() {
        out.xmlElementClose();
    }

    protected void writeString( Model model, String key, String value ) {
        openModelAttribute( model, key, TAG_STRING );
        writeElement( "key", key );
        writeElement( "value", value );
        closeModelAttribute();
    }

    protected void writeInteger( Model model, String key, Integer value ) {
        openModelAttribute( model, key, TAG_INTEGER );
        writeElement( "key", key );
        writeElement( "value", value.toString() );
        closeModelAttribute();
    }

    protected void writeDouble( Model model, String key, Double value ) {
        openModelAttribute( model, key, TAG_DOUBLE );
        writeElement( "key", key );
        writeElement( "value", value.toString() );
        closeModelAttribute();
    }

    protected void writeColor( Model model, String key, Color value ) {
        int c = new Integer( value.getRGB() ).intValue();
        openModelAttribute( model, key, TAG_COLOR );
        writeElement( "key", key );
        //writeElement( "value", "#"+Integer.toHexString( c ) );
        writeElement( "value", Integer.toString( c ) );
        closeModelAttribute();
    }

    protected void writePoint( Model model, String key, Point value ) {
        openModelAttribute( model, key, TAG_POINT );
        writeElement( "key", key );
        writeElement( "x", (new Integer( (int)value.getX() )).toString() );
        writeElement( "y", (new Integer( (int)value.getY() )).toString() );
        closeModelAttribute();
    }

    protected void writePoint2D( Model model, String key, Point2D value ) {
        openModelAttribute( model, key, TAG_POINT );
        writeElement( "key", key );
        writeElement( "x", (new Double( value.getX() )).toString() );
        writeElement( "y", (new Double( value.getY() )).toString() );
        closeModelAttribute();
    }

    protected void writeVector( Model model, String key, Vector value ) {
        Vector v = (Vector)value;
        openModelAttribute( model, key, TAG_VECTOR );
        writeElement( "key", key );
        writeElement( "size", String.valueOf( value.size() ) );
        for ( int i=0; i<v.size(); i++ )
            writeObject( model, "#"+i, v.get( i ) );
        closeModelAttribute();
    }

    protected void writeURL( Model model, String key, URL value ) {
        openModelAttribute( model, key, TAG_URL );
        writeElement( "key", key );
        String url = value.toExternalForm();
        // -----
        // Workaround: in JDK1.3 ist folgender Fehler: eine lokale URL
        // wird zu "file://localhostC:/dateiname.ext" konvertiert,
        // obwohl es "file://localhost/C:/dateiname.ext" sein m��te.
        // Wenn der Fix nicht mehr gebraucht wird, dann die folgenden
        // Zeilen l�schen:
        if ( url.startsWith( "file://localhost" ) ) {
            if ( url.length()>16 && url.charAt( 16 )!='/' )
                url = "file://localhost/"+value.getPath();
        }
        // -----
        if ( doc.getContext()!=null ) {
            // die URL soll relativ zum Kontext sein...
            String base = doc.getContext().toExternalForm();
            int len = Math.min( base.length(), url.length() );
            int snip = -1;
            for ( int i=0; i<len; i++ ) {
                if ( base.charAt( i )!=url.charAt( i ) )
                    break;
                if ( base.charAt( i )=='/' )
                    snip = i;
            }
            if ( snip>0 )
                url = url.substring( snip+1 );
        }
        writeElement( "value", url );
        closeModelAttribute();
    }

    protected void writeRawObject( Model model, String key,
                                   Serializable obj ) {
        ByteArrayOutputStream data = new ByteArrayOutputStream();
        try {
            ObjectOutputStream stream = new ObjectOutputStream( data );
            stream.writeObject( obj );
            openModelAttribute( model, key, TAG_OBJECT );
            writeElement( "key", key );
            try {
                BASE64Encoder enc = new BASE64Encoder();
                writeElement( "value", enc.encodeBuffer( data.toByteArray() ) );
            } catch ( Exception e2 ) {
            }
            closeModelAttribute();
        } catch ( IOException e1 ) {
        }
    }

    protected void writeObject( Model model, String key, Object obj ) {
        if ( !key.startsWith( WidgetModel.TEMP_PREFIX ) ) {
            if ( obj instanceof WidgetModel ) {
                writeModelData( (WidgetModel)obj );
            } else if ( obj instanceof String ) {
                writeString( model, key, (String)obj );
            } else if ( obj instanceof Integer ) {
                writeInteger( model, key, (Integer)obj );
            } else if ( obj instanceof Double ) {
                writeDouble( model, key, (Double)obj );
            } else if ( obj instanceof Color ) {
                writeColor( model, key, (Color)obj );
            } else if ( obj instanceof URL ) {
                writeURL( model, key, (URL)obj );
            } else if ( obj instanceof Point ) {
                writePoint( model, key, (Point)obj );
            } else if ( obj instanceof Point2D ) {
                writePoint2D( model, key, (Point2D)obj );
            } else if ( obj instanceof Vector ) {
                writeVector( model, key, (Vector)obj );
            } else if ( obj instanceof Serializable ) {
                writeRawObject( model, key, (Serializable)obj );
            } else {
                try {
                    EventLog.out.put( EventLog.WARN, this,
                                      "Unhandled data class: "
                                      +obj.getClass().getName() );
                } catch ( Exception ex ) {
                    System.err.println( "DocumentWriter: unhandled data: "+obj );
                }
            }
        }
    }

    protected void writeModelData( Model data ) {
        out.xmlElementOpen( "assoc" );
        writeElement( "name", data.getName() );
        out.xmlElementOpen( "items" );
        for ( Iterator iter = data.getIterator(); iter.hasNext(); ) {
            String key = iter.next().toString();
            Object obj = data.get( key );
            writeObject( data, key, obj );
        }
        out.xmlElementClose();
        out.xmlElementClose();
    }

    public void write() {
        out.xmlBegin( "pakma-project", "pakma.dtd" );
        writeElement( "title", doc.getTitle() );
        writeElement( "creator", "JPAKMA "+Application.getVersion() );
        writeElement( "author", doc.getAuthor() );
        writeElement( "date",
                      DateFormat.getDateInstance().format( new Date() ) );
        writeElement( "keywords", "" );

        out.xmlElementOpen( "assoc" );
        writeElement( "name", "/" );
        out.xmlElementOpen( "items" );
        for ( Iterator iter = doc.getIterator(); iter.hasNext(); ) {
            String key = iter.next().toString();
            writeModelData( (Model)doc.get( key ) );
        }
        out.xmlElementClose();
        out.xmlElementClose();

        out.xmlEnd();
        out.flush();
    }
}
