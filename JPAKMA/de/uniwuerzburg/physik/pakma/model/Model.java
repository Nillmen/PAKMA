package de.uniwuerzburg.physik.pakma.model;

import java.util.*;
import java.awt.*;
import java.awt.geom.*;
import java.net.URL;
import de.uniwuerzburg.physik.pakma.util.*;

/**
 * Diese Klasse ist von Observable abgeleitet, bei �nderungen an den
 * Attributwerten werden alle registrierten Beobachter (Interface
 * Observer) benachrichtigt. Werden umfangreiche �nderungen an den
 * Daten vorgenommen oder werden mehrere WidgetModels modifiziert und
 * sollen erst nach Abschlu� <b>aller</b> �nderungen die Observer
 * benachrichtigt werden, so stehen daf�r die beiden Funktionen
 * beginTransaction() und endTransaction() der Document-Klasse zur
 * Verf�gung.
 *
 * @version $Revision: 1.22 $
 *
 * @see Observable
 * @see Document
 **/

public class Model extends Observable {
    protected AttrGroup defaultGroup = new AttrGroup( null );
    protected int flags = 0;
    protected String name;
    protected Document doc;
    protected Hashtable attributes;
    protected Hashtable userInfo = null;
    private Vector accessListeners = null;
    private Hashtable groups = null;

    protected Model( Document doc ) {
        this.doc = doc;
        attributes = new Hashtable();
    }

    public Model( Document doc, String name ) {
        this( doc );
        this.name = name;
    }

    // ----------------------------------------------------------------

    public void addAccessListener( ModelAccessEventListener l ) {
        synchronized( this ) {
            if ( accessListeners==null )
                accessListeners = new Vector();
            if ( !accessListeners.contains( l ) )
                accessListeners.add( l );
        }
    }

    public void removeAccessListener( ModelAccessEventListener l ) {
        synchronized( this ) {
            if ( accessListeners!=null ) {
                accessListeners.remove( l );
                if ( accessListeners.isEmpty() )
                    accessListeners = null;
            }
        }
    }

    protected void fireAccessEvent( ModelAccessEvent e ) {
        if ( accessListeners!=null ) {
            Iterator i = accessListeners.iterator();
            while ( i.hasNext() ) {
                ModelAccessEventListener l
                    = (ModelAccessEventListener)i.next();
                l.modelAccessEvent( e );
            }
        }
    }

    protected boolean hasAccessListeners() {
        return accessListeners!=null;
    }

    // ----------------------------------------------------------------

    /**
     * die in jedem Model enthaltenen Flags sind eine M�glichkeit einfache
     * Statusinformationen von 'au�en' in ein Model einzubringen. Von der
     * Klasse Model selbst wird dieser Integer-Wert nicht verwendet.
     * @see #setFlags(int)
     **/
    public int getFlags() {
        return flags;
    }

    /**
     * @see #getFlags()
     **/
    public void setFlags( int flags ) {
        this.flags = flags;
    }

    /**
     * �berschriebene Methode der Observable-Klasse: setzt die changed-Flags
     * der Attribut-Klassen zur�ck
     **/
    public void notifyObservers( Object arg ) {
        super.notifyObservers( arg );
        defaultGroup.clearChanged();
        if ( groups!=null ) {
            synchronized( groups ) {
                Enumeration e = groups.elements();
                while ( e.hasMoreElements() )
                    ((AttrGroup)e.nextElement()).clearChanged();
            }
        }
    }

    /**
     * Ergibt die Zahl der Attribute in diesem Model
     **/
    public int getCount() {
        return attributes.size();
    }

    /**
     * Liefert den Namen des Datenobjektes
     **/
    public String getName() {
        return name;
    }

    protected void setName( String name ) {
        this.name = name;
    }

    /**
     * Gibt das Document zur�ck, zu dem dieses Model geh�rt
     **/
    public Document getDocument() {
        return doc;
    }

    public void beginTransaction() {
        doc.beginTransaction();
    }

    public void endTransaction() {
        doc.endTransaction();
    }

    /**
     * Die Funktion fireChangeEvent() wird nach jeder �nderung an den
     * Daten des WidgetModels aufgerufen. Befinden sich das Model
     * bzw. das Document nicht in einer Transaktion, werden die
     * verbundenen Observer sofort benachrichtigt.  Andernfalls wird
     * die Document-Instanz eine zeitverz�gerte Benachrichtigung
     * (nach Ende der Transaktion oder in festen Zeitabst�nden)
     * versenden
     **/
    public void fireChangeEvent() {
        setChanged();
        doc.fireModelChangeEvent( this );
    }

    public Iterator iterator() {
        return new EnumIterator( attributes.keys() );
    }

    public Iterator getIterator() {
        return iterator();
    }

    public Set getAttributeKeys() {
        return attributes.keySet();
    }

    /**
     * Zuordnung eines - bereits vorhandenen! - Attributs zu einer
     * Attribut-Gruppe. Die Attribut-Gruppe wird angelegt, sofern sie nicht
     * bereits existiert
     **/
    public synchronized boolean assignGroup( Object key, String name ) {
        if ( !contains( key ) || name==null )
            return false;
        return assignGroup( (ModelAttr)attributes.get( key ), name );
    }

    protected boolean assignGroup( ModelAttr attr, String name ) {
        if ( attr==null || name==null )
            return false;
        if ( groups==null )
            groups = new Hashtable();
        AttrGroup group;
        if ( groups.containsKey( name ) )
            group = (AttrGroup)groups.get( name );
        else
            groups.put( name, group = new AttrGroup( name ) );
        attr.setGroup( group );
        return true;
    }

    public String getGroupName( Object key ) {
        synchronized( attributes ) {
            ModelAttr i = (ModelAttr)attributes.get( key );
            return i!=null?i.getGroupName():null;
        }
    }

    public boolean hasGroupChanged( String group ) {
        if ( group==null )
            return defaultGroup.hasChanged();
        else {
            AttrGroup g = (AttrGroup)groups.get( group );
            return g!=null?g.hasChanged():false;
        }
    }

    /**
     * diese Methode liefert stets true, oder - sofern das Attribut einer
     * Gruppe zugewiesen wurde - wenn sich eines der zur gleichen Gruppe
     * geh�renden Attribute ge�ndert hat.
     * @see assignGroup(Object,String)
     **/
    public boolean hasChanged( Object key ) {
        synchronized( attributes ) {
            ModelAttr i = (ModelAttr)attributes.get( key );
            return i!=null?i.hasChanged():false;
        }
    }

    protected Object putValue( Object key, Object value, boolean notify ) {
        Object o;
        ModelAttr i;

        synchronized( attributes ) {
            i = (ModelAttr)attributes.get( key );
            if ( i==null ) {
                o = null;
                attributes.put( key, i=new ModelAttr( key, value ) );
                // Wenn alle in eine Defaultgruppe sollen, dann folgendes:
                i.setGroup( defaultGroup );
                // ansonsten jedes Attribut in eine eigene Gruppe:
                //    assignGroup( i, key.toString() );
            } else {
                o = i.getData();
                i.setData( value );
            }
            i.setChanged();
        }

        doc.setModified();

        if ( notify && hasAccessListeners() )
            fireAccessEvent( new ModelAccessEvent( this,
                                                   i==null
                                                   ?AccessEvent.CREATE_EVENT
                                                   :AccessEvent.PUT_EVENT,
                                                   key ) );
        
        return o;
    }

    public Object putSilent( Object key, Object value ) {
        return putValue( key, value, false );
    }
    
    public Object put( Object key, Object value ) {
        Object o = putValue( key, value, true );
        fireChangeEvent();
        return o;
    }

    public Object getSilent( Object key, Object def ) {
        if ( key==null )
            return def;
        ModelAttr i = (ModelAttr)attributes.get( key );
        return i==null?def:i.getData();
    }
    
    public Object getSilent( Object key ) {
        return getSilent( key, null );
    }
    
    public Object get( Object key ) {
        if ( key==null )
            return null;
        else {
            if ( hasAccessListeners() )
                fireAccessEvent( new ModelAccessEvent( this,
                                                       AccessEvent.GET_EVENT,
                                                       key ) );
            ModelAttr i = (ModelAttr)attributes.get( key );
            return i==null?null:i.getData();
        }
    }

    public Object get( Object key, Object def ) {
        Object o = get( key );
        return o!=null?o:def;
    }

    public boolean contains( Object key ) {
        return key==null?false:attributes.containsKey( key );
    }

    public Object remove( Object key ) {
        if ( key==null )
            return null;
        else {
            ModelAttr i = (ModelAttr)attributes.remove( key );
            if ( hasAccessListeners() )
                fireAccessEvent( new ModelAccessEvent( this,
                                                   AccessEvent.REMOVE_EVENT,
                                                   key ) );
            if ( i!=null ) {
                doc.setModified();
                i.setChanged();
                fireChangeEvent();
                return i.getData();
            } else
                return null;
        }
    }

    public Object removeSilent( Object key ) {
        if ( key==null )
            return null;
        else {
            ModelAttr i = (ModelAttr)attributes.remove( key );
            if ( i!=null ) {
                doc.setModified();
                i.setChanged();
                return i.getData();
            } else
                return null;
        }
    }
    
    protected static class AttrGroup {
        private boolean changed = false;
        private String name = null;

        public AttrGroup( String name ) {
            this.name = name;
        }

        public boolean hasChanged() {
            return changed;
        }

        public void clearChanged() {
            changed = false;
        }

        public void setChanged() {
            changed = true;
        }

        public String getName() {
            return name;
        }

        public int hashCode() {
            return name.hashCode();
        }
    }

    protected static class ModelAttr {
        private Object key;
        private Object data;
        private AttrGroup group;

        public ModelAttr( Object key ) {
            this( key, null );
        }

        public ModelAttr( Object key, Object data ) {
            this.key = key;
            this.data = data;
            this.group = null;
        }

        public Object getKey() {
            return key;
        }

        public Object getData() {
            return data;
        }

        public void setData( Object data ) {
            this.data = data;
        }

        public AttrGroup getGroup() {
            return group;
        }

        public String getGroupName() {
            return group==null?null:group.getName();
        }

        public void setGroup( AttrGroup group ) {
            this.group = group;
        }

        public boolean hasChanged() {
            return group==null?true:group.hasChanged();
        }

        public void setChanged() {
            if ( group!=null )
                group.setChanged();
        }

        public void clearChanged() {
            if ( group!=null )
                group.clearChanged();
        }
    }
    
    // --------------------------------------------------------------------
    
    public int getInt( String key, int defvalue ) {
        Object o = get( key );
        try {
            if ( o==null )
                return defvalue;
            else if ( o instanceof Double )
                return (int)((Double)o).doubleValue();
            else
                return ((Integer)o).intValue();
        } catch ( Exception e ) {
            EventLog.out.put( EventLog.WARN, this, e.getMessage() );
            return defvalue;
        }
    }
    
    public int getInt( String key ) {
        return getInt( key, 0 );
    }
    
    public void setInt( String key, int n ) {
        put( key, new Integer( n ) );
    }

    public double getDouble( String key, double defvalue ) {
        Object o = get( key );
        try {
            if ( o==null )
                return defvalue;
            else if ( o instanceof Integer )
                return (double)((Integer)o).intValue();
            else
                return ((Double)o).doubleValue();
        } catch ( Exception e ) {
            EventLog.out.put( EventLog.WARN, this, e.getMessage() );
            return defvalue;
        }
    }
    
    public double getDouble( String key ) {
        return getDouble( key, 0.0 );
    }
    
    public void setDouble( String key, double d ) {
        put( key, new Double( d ) );
    }
    
    public String getString( String key, String defvalue ) {
        Object o = get( key );
        return o==null?defvalue:o.toString();
    }
    
    public String getString( String key ) {
        return getString( key, "" );
    }
    
    public void setString( String key, String s ) {
        put( key, s );
    }
    
    public Color getColor( String key, Color defvalue ) {
        Object o = get( key );
        if ( o==null ) 
            return defvalue;
        else {
            try {
                return (Color)o;
            } catch ( Exception e ) {
                EventLog.out.put( EventLog.WARN, this, e.getMessage() );
                return defvalue;
            }
        }
    }
    
    public Color getColor( String key ) {
        return getColor( key, Color.black );
    }
    
    public void setColor( String key, Color c ) {
        put( key, c );
    }
    
    public URL getURL( String key, URL defvalue ) {
        Object o = get( key );
        if ( o!=null ) {
            if ( o instanceof URL )
                return (URL)o;
            else {
                try {
                    if ( doc!=null && doc.getContext()!=null )
                        o = new URL( doc.getContext(), o.toString() );
                    else
                        o = new URL( o.toString() );
                    putValue( key, o, false ); // h�stel...
                    return (URL)o;
                } catch ( Exception e ) {
                    EventLog.out.put( EventLog.WARN, this, e );
                }
            }
        }
        return defvalue;
    }
    
    public URL getURL( String key ) {
        return getURL( key, null );
    }
    
    public void setURL( String key, URL url ) {
        put( key, url );
    }
    
    public Point2D getPoint( String key, Point2D defvalue ) {
        Object o = get( key );
        if ( o==null ) 
            return defvalue;
        else {
            try {
                return (Point2D)o;
            } catch ( Exception e ) {
                EventLog.out.put( EventLog.WARN, this, e.getMessage() );
                return defvalue;
            }
        }
    }
    
    public Point2D getPoint( String key ) {
        Point2D retval = getPoint( key, null );
        return retval!=null?retval:new Point();
    }
    
    public void setPoint( String key, Point p ) {
        setPoint( key, new Point2D.Double( p.getX(), p.getY() ) );
    }
    
    public void setPoint( String key, Point2D p ) {
        put( key, p );
    }
    
    private final static Integer VAL_TRUE = new Integer( 1 );
    private final static Integer VAL_FALSE = new Integer( 0 );
    
    public boolean getBoolean( String key, boolean defvalue ) {
        Object o = get( key );
        try {
            return o==null?defvalue:((Integer)o).intValue()==1;
        } catch ( Exception e ) {
            return defvalue;
        }
    }
    
    public boolean getBoolean( String key ) {
        return getBoolean( key, false );
    }
    
    public void setBoolean( String key, boolean b ) {
        put( key, b?VAL_TRUE:VAL_FALSE );
    }
}
