package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.Color;
import java.awt.Graphics;
import java.awt.geom.Point2D;
import java.util.Observable;
import java.util.Vector;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;


public class ConnectionWidget extends ConnectionWidgetBase
    implements DocumentAccessEventListener {
    public final static String VIA_PREFIX = "via#";
    public final static String ATTR_VIA_COUNT = VIA_PREFIX+"count";
    public final static String ATTR_FROM = "from";
    public final static String ATTR_TO = "to";
    public final static String TERM_SEP = "@";

    private int snap = 3;
    private WidgetModel from;
    private WidgetModel to;
    private Vector pylons;
    private Vector lines;
    private int count = -1;
    private String prevFrom, prevTo;

    public ConnectionWidget() {
        pylons = new Vector();
        lines = new Vector();
    }

    public ConnectionWidget( WidgetModel model ) {
        super( model );
    }

    public void setModel( WidgetModel model ) {
        if ( getModel() != null ) {
            Document d = getModel().getDocument();
            d.removeAccessListener( this );
        }
        super.setModel( model );
        if ( getModel() != null ) {
            Document d = getModel().getDocument();
            d.addAccessListener( this );
        }
    }

    protected void finalize() throws Throwable {
        if ( getModel()!=null )
            getModel().getDocument().removeAccessListener( this );
	super.finalize();
    }

    public String getPreferredPanelID() {
        return "PM";
    }
    
    public Color getPreferredColor() {
        return Color.black;
    }

    public void paintComponent( Graphics g ) {
        super.paintComponent( g );            
    }

    public void remove() {
        removeChildren();
        super.remove();
    }

    protected void removeChildren() {
        for ( int i=0; i<lines.size(); i++ )
            if ( lines.get( i )!=null ) 
                ((Widget)lines.get( i )).remove();
        for ( int i=0; i<pylons.size(); i++ )
            if ( pylons.get( i )!=null ) 
                ((Widget)pylons.get( i )).remove();
        pylons = new Vector();
        lines = new Vector();
    }

    private static class ModelKey {
        public WidgetModel model;
        public String key;
    }

    protected ModelKey decodeEntry( String s ) {
        int idx = (s==null?-1:s.indexOf( TERM_SEP ));
        if ( idx<=0 )
            return null;
        else {
            Document doc = getDocument();
            ModelKey mk = new ModelKey();
            try {
                mk.model = (WidgetModel)doc.get( s.substring( 0, idx ) );
            } catch ( Exception e ) {
                return null;
            }
            try {
                mk.key = s.substring( idx+1, s.length() );
            } catch ( Exception e ) {
                mk.key = "";
            }
            return mk;
        }
    }

    protected ConnectionLineWidget createLine( ModelKey from,
                                               ModelKey to ) {
        ConnectionLineWidget clw =
            new ConnectionLineWidget( getModel(),
                                      from.model, from.key,
                                      to.model, to.key );
        getPanel().add( clw, -1 );
        clw.addMouseListener( clw.getControl() );
        return clw;
    }

    protected PylonWidget createPylon( ModelKey pos ) {
        PylonWidget pw = new PylonWidget( pos.model, pos.key );
        getPanel().add( pw, 0 );
        ControlStrategy ctrl = pw.getControl();
        pw.addMouseListener( ctrl );
        pw.addMouseMotionListener( ctrl );
        return pw;
    }

    protected void update( Observable o ) {
        if ( o != model )
            return;

        super.update( o );

        if ( getPanel()!=null ) {
            /* die Widgets der Verbindung m�ssen nur dann neu aufgebaut
             * werden, wenn ein St�tzpunkt hinzugef�gt oder gel�scht
             * wurde oder sich der Start- oder Endpunkt ge�ndert hat.
             */
            int actcount = model.getInt( ATTR_VIA_COUNT );
            if ( count==actcount 
                 && model.getString( ATTR_FROM )==prevFrom
                 && model.getString( ATTR_TO )==prevTo )
                return;

            count = actcount;
            prevFrom = model.getString( ATTR_FROM );
            prevTo = model.getString( ATTR_TO );

            removeChildren();

            ModelKey from = decodeEntry( prevFrom );
            ModelKey to = decodeEntry( prevTo );

            if ( !getDocument().contains( from.model )
                 || !getDocument().contains( to.model ) )
                return;

            ModelKey prev = from;
            ModelKey pos = new ModelKey();
            for ( int i=0; i<count; i++ ) {
                pos.key = VIA_PREFIX+i;
                pos.model = model;
                Object obj = model.get( pos.key );
                if ( obj==null || !(obj instanceof Point2D) )
                    continue;
                if ( i>=pylons.size() )
                    pylons.setSize( i+1 );
                if ( pylons.get( i )==null ) {
                    PylonWidget pw = createPylon( pos );
                    pylons.set( i, pw );
                    if ( prev!=null )
                        lines.add( createLine( prev, pos ) );
                    prev.key = pos.key;
                    prev.model = pos.model;
                    pos = new ModelKey();
                }
            }
            if ( to!=null && prev!=null )
                lines.add( createLine( prev, to ) );
        }
    }

    static public int getViaIndex( String key ) {
        int idx;

        if ( key.startsWith( ConnectionWidget.VIA_PREFIX ) ) {
            try {
                String s = 
                    key.substring( ConnectionWidget.VIA_PREFIX.length() );
                idx = Integer.parseInt( s );
            } catch ( Exception e ) {
                idx = -1;
            }
        } else
            idx = -2;
        return idx;
    }

    static public String makeViaKey( int idx ) {
        return ConnectionWidget.VIA_PREFIX+(idx<0?-idx:idx);
    }

    static public String extractWidgetName( String node ) {
        int idx = node!=null?node.indexOf( TERM_SEP ):-1;
        return idx>=0?node.substring( 0, idx ):"";
    }

    public void documentAccessEvent( DocumentAccessEvent e ) {
        if ( e.getID()==AccessEvent.REMOVE_EVENT ) {
            WidgetModel wm = (WidgetModel)e.getData();
            if ( wm==null )
                return;
            String wmName = wm.getName();
            String tmp = getModel().getString( ATTR_FROM );
            if ( !wmName.equals( extractWidgetName( tmp ) ) ) {
                tmp = getModel().getString( ATTR_TO );
                if ( !wmName.equals( extractWidgetName( tmp ) ) )
                    return;
            }
            // "Billigl�sung": Verbindung killen. An dieser trivialen L�sung
            // gibt es einen Sch�nheitsfehler: die Verbindung wird bei einem
            // Undo nicht mehr hergestellt.  Die "lange L�sung" lautet:
            // UndoManager um eine Methode "chainWithLastCommand" erweitern,
            // die nix anderes macht, als ein CompoundCommand zu erstellen,
            // das letzte Command in der Undo-Liste dort reinwirft und
            // anstelle dieses Commands das CompoundCommand in die Liste
            // reinstellt. Danach h�ngt es das von hier �bergebene
            // Verbindung-L�schen-Kommando hinten an das Compound-Command an
            // (NICHT an die Undo-Liste (falls das jemand anderes als ich
            // selbst lesen/implementieren sollte))
            getModel().getDocument().remove( getModel() );
        }
    }
}
