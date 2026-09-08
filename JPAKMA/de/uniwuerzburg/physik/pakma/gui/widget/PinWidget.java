package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.Color;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.Point;
import java.awt.RenderingHints;
import java.awt.geom.Point2D;
import java.util.Observable;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;

/**
 * PinWidget
 *
 * Im Model stehen hier die Koordinaten des Zentrums als x,y-Koordinate.
 *
 * @version $Revision: 1.30 $
 **/

public class PinWidget extends AnimWidgetBase
    implements DesignTool, DocumentAccessEventListener {
    private final static Color PIN_COLOR = new Color( 236, 190, 24 );
    public final static int PIN_DIAMETER = 18;
    public final static String ATTR_TARGET_COUNT = "targetCount";
    public final static String ATTR_TARGET_NAME  = "targetName";
    public final static String ATTR_TARGET_POINT = "targetKey";
    public final static String ATTR_RIGID_CONNECTION = "rigidconnection";
    public final static String ATTR_ANGLE = "angle";

    public PinWidget( WidgetModel model ) {
        super( model );
        setOpaque( false );
    }

    public PinWidget() {
        super();
        setOpaque( false );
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

    public Dimension getPreferredSize( int size ) {
        return new Dimension( PIN_DIAMETER, PIN_DIAMETER );
    }

    public Color getPreferredColor() {
        return PIN_COLOR;
    }

    public WidgetModifier getMoveModifier() {
        return new PinWidgetModifier( this );
    }

    public WidgetModifier getResizeModifier() {
        return new PinWidgetModifier( this );
    }

    public WidgetModifier getRotateModifier() {
        return new PinWidgetModifier( this );
    }

    public PropertyDialog createPropertyDialog() {
        Model model = getModel();
        PropertyDialog pd = super.createPropertyDialog();
        if (pd == null)
            pd = new PropertyDialog(model);
        PropertyDialogSheet s = new PinDialogSheet(pd, model.getName());
        pd.addSheet(s, PropertyDialog.FRONT);
        return pd;
    }

    public ContextMenu getContextMenu() {
        ContextMenu m = super.getContextMenu();
        m.add( LT( "Clear connections" ), new ClearPinConnectionAction() );
        return m;
    }

    protected void paintBackground( Graphics g ) {
    }

    protected void paintBorder( Graphics g ) {
    }

    public void paint( Graphics g ) {
        if ( isAntiAliased ) {
            ((Graphics2D)g).setRenderingHint( RenderingHints.KEY_ANTIALIASING,
                                              RenderingHints.VALUE_ANTIALIAS_ON );
        }
        g.setColor( color );
        g.fillOval( 0, 0, PIN_DIAMETER - 1, PIN_DIAMETER - 1 );
        g.setColor( Color.black );
        g.drawOval( 0, 0, PIN_DIAMETER - 1, PIN_DIAMETER - 1 );
        g.fillOval( PIN_DIAMETER/3, PIN_DIAMETER/3,
                    PIN_DIAMETER/3, PIN_DIAMETER/3 );
        
        double phi = model.getDouble( WidgetModel.ATTR_ANGLE );
        g.drawLine( PIN_DIAMETER/2, PIN_DIAMETER/2,
        	    (int) ( PIN_DIAMETER/2 + PIN_DIAMETER/3 * Math.cos( phi ) ),
        	    (int) ( PIN_DIAMETER/2 + PIN_DIAMETER/3 * Math.sin( phi ) ) );
        
        super.paint( g );
    }

    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
        wm.setInt( WidgetModel.ATTR_X, pos.x );
        wm.setInt( WidgetModel.ATTR_Y, pos.y );
        Color color = getPreferredColor();
        wm.setColor( WidgetModel.ATTR_COLOR, color==null?Color.blue:color );
        wm.setInt( ATTR_RIGID_CONNECTION, 1 );
        wm.setDouble( ATTR_ANGLE, 0.0 );
    }

    public void update( Observable o ) {
        color = model.getColor( WidgetModel.ATTR_COLOR );
        int x = model.getInt( WidgetModel.ATTR_X );
        int y = model.getInt( WidgetModel.ATTR_Y );
        int d = PIN_DIAMETER;
        setBounds( x - d / 2, y - d / 2, d, d );
        boolean hidden = model.getBoolean( WidgetModel.ATTR_HIDDEN );
        setVisible( !hidden );
    }

    public boolean isResizeable() {
        return false;
    }

    public Point2D getCenterFromModel( WidgetModel wm ) {
        int x = wm.getInt( WidgetModel.ATTR_X );
        int y = wm.getInt( WidgetModel.ATTR_Y );
        return new Point2D.Double( x, y );
    }

    public Command getMoveCommand( WidgetModel wm, double x, double y ) {
        return new PinWidgetMoveCommand( wm, new Point2D.Double( x, y ) );
    }

    public Command getResizeCommand( WidgetModel wm, double w, double h ) {
        return null;
    }

    public Command getRotateCommand( WidgetModel wm, double angle ) {
        return new PinWidgetRotateCommand( wm, new Double( angle ) );
    }

    public Command getShearCommand( WidgetModel wm, double angle ) {
        return null;
    }

    /**
     * Generiert die PASCL-Befehle <code>moveTo()</code>
     * und <code>rotate()</code>.
     **/
    protected String getBoundsScript( WidgetModel wm ) {
        if ( wm == null )
            return null;
        String sx = wm.getString( PinDialogSheet.ATTR_TERM_X );
        String sy = wm.getString( PinDialogSheet.ATTR_TERM_Y );
        String sa = wm.getString( PinDialogSheet.ATTR_TERM_ANGLE );
        boolean bx = sx==null || sx.equals("");
        boolean by = sy==null || sy.equals("");
        boolean ba = sa==null || sa.equals("");
        if ( bx && by && ba )
            return null;
        String name = "<"+wm.getName()+">.";
        String script = "";
        if ( !(bx && by)  ) {
            if ( bx )
                sx = String.valueOf( wm.getInt( WidgetModel.ATTR_X ) );
            if ( by )
                sy = String.valueOf( wm.getInt( WidgetModel.ATTR_Y ) );
            script += name + "moveTo( "+sx+", "+sy+" );";
        }
        if ( !ba )
            script += name + "rotate( "+sa+" );";
        return script;
    }

    // daraus sollte man ein Command machen, dann l��t es sich zum manuellen
    // Entfernen von Verbindungen nutzen, aber wat soll's, jetzt kommt es
    // erstmal hier rein...
    public void removeTarget( WidgetModel wm ) {
        WidgetModel m = getModel();
        int i = 0;
        String key1, key2 = ATTR_TARGET_NAME+i;
        String v1, v2;

        while ( (v1 = m.getString( key2, null )) != null ) {
            if ( v1.equals( wm.getName() ) )
                break;
            key2 = ATTR_TARGET_NAME+(++i);
        }
        if ( v1==null )
            return;
        try {
            m.beginTransaction();
            while ( true ) {
                key1 = ATTR_TARGET_NAME+(++i);
                v1 = m.getString( key1, null );
                if ( v1!=null )
                    m.setString( key2, v1 );
                else
                    m.remove( key2 );
                v2 = m.getString( ATTR_TARGET_POINT+i, null );
                if ( v2!=null )
                    m.setString( ATTR_TARGET_POINT+(i-1), v2 );
                else
                    m.remove( ATTR_TARGET_POINT+(i-1) );
                key2 = key1;
                if ( v1==null )
                    break;
            }
            m.setInt( ATTR_TARGET_COUNT, i-1 );
        } finally {
            m.endTransaction();
        }
    }

    public void documentAccessEvent( DocumentAccessEvent e ) {
        if ( e.getID()==AccessEvent.REMOVE_EVENT ) {
            WidgetModel wm = (WidgetModel)e.getData();
            // nachkucken, ob wir das WidgetModel in der Liste
            // stehen haben. Wenn ja: kicken
            // unsch�n: bei jedem Entfernen eines Models wird in allen
            // PinWidgets die gleiche lineare Suchaktion ausgel�st. Da die
            // Zahl der Widgets aber gering ist und die Entfernungen
            // normalerweise lediglich im Editiermodus vorkommen, ist das zu
            // verschmerzen
            removeTarget( wm );
        }
    }
}
