package de.uniwuerzburg.physik.pakma.model;

import java.awt.*;
import java.net.URL;
import de.uniwuerzburg.physik.pakma.util.*;


/**
 * WidgetModel ist das von allen Pakma-Widgets verwendete Daten-Model.
 *
 * @version $Revision: 1.34 $
 **/

/* kleine Anmerkung: der Name des WidgetModels ist fix! Es wird noch
 * ein weiterer Name eingef�hrt werden, der vom Benutzer ge�ndert
 * werden darf und nur der Anzeige dient
 */

public class WidgetModel extends Model {
    public final static String TEMP_PREFIX = "~";
    public final static String INTERNAL_PREFIX = "_";
    public final static String ATTR_CLASS = "__CLASS__";
    public final static String ATTR_PANELID = "__PID__";
    public final static String ATTR_DISPLAY_NAME = "__NAME__";
    public final static String ATTR_X = "x";
    public final static String ATTR_Y = "y";
    public final static String ATTR_WIDTH = "width";
    public final static String ATTR_HEIGHT = "height";
    public final static String ATTR_COLOR = "color";
    public final static String ATTR_BORDER_COLOR = "bordercolor";
    public final static String ATTR_ANGLE = "angle";
    public final static String ATTR_GROUP = "group";
    public final static String ATTR_ZORDER = "zorder";
    public final static String ATTR_HIDDEN = "hidden";
    public final static String ATTR_LOCKED = "locked";
    public final static String ATTR_STAMP = "stamp";
    public final static String ATTR_POINTER = "pointer";
    public final static String ATTR_IMAGE = "image";
    public final static String ATTR_ONCHANGE_SCRIPT = "onChangeScript";

    public WidgetModel( Document doc ) {
        super( doc );
    }

    public WidgetModel( Document doc, String name ) {
        super( doc, name );
    }

    public void setName( String name ) {
        super.setName( name );
    }

    public String getDisplayName() {
        Object o = get( ATTR_DISPLAY_NAME );
        return o==null?getName():o.toString();
    }

    public void setDisplayName( String name ) {
        put( ATTR_DISPLAY_NAME, name );
    }

    public void setClassName( Object owner ) {
        setString( ATTR_CLASS, owner.getClass().getName() );
    }

    public String getClassName() {
        return getString( ATTR_CLASS );
    }

    public String getPanelID() {
        Object o = get( ATTR_PANELID );
        return o==null?null:o.toString();
    }

    public void setPanelID( String id ) {
        put( ATTR_PANELID, id );
    }

    public Image getImage( String key, Image defvalue ) {
        Object o = get( key );
        if ( o==null ) {
            return defvalue;
        } else if ( o instanceof Image ) {
            return (Image)o;
        } else if ( o instanceof URL ) {
            return Toolkit.getDefaultToolkit().getImage( (URL)o );
        } else
            EventLog.out.put( EventLog.WARN, this,
                              "Unable to load image from attribute '"
                              +key+"'" );
        return null;
    }

    public Image getImage( String key ) {
        return getImage( key, null );
    }

    public void setImage( String key, Image img ) {
    }

    public void setImage( String key, URL url ) {
        put( key, url );
    }

    public int getZOrder() {
        return getInt( ATTR_ZORDER, -1 );
    }

    public void setZOrder( int order ) {
        setInt( ATTR_ZORDER, order );
    }

//      public Vector getVector( String key ) {
//          Object o = get( key );
//          if ( o==null ) 
//              return new Vector();
//          else {
//              try {
//                  return (Vector)o;
//              } catch ( Exception e ) {
//                  EventLog.out.put( EventLog.WARN, this, e.getMessage() );
//                  return new Vector();
//              }
//          }
//      }

//      public void setVector( String key, Vector v ) {
//          put( key, v );
//      }
}
