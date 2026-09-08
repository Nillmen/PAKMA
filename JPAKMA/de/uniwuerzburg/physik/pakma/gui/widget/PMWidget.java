package de.uniwuerzburg.physik.pakma.gui.widget;

import java.util.*;
import java.awt.*;
import java.awt.geom.*;
import javax.swing.*;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;

/**
 * PMWidget ist die Basis aller Widgets, die im Physikalischen Modell
 * (in PAKMA "VisEdit" genannt) verwendet werden. Die
 * Hauptunterschiede zu den Widgets der Animationsanzeige sind wie
 * folgt:
 *
 * <ul>
 *   <li>PMWidgets haben fixe Gr��en, die sich nur stufenweise
 *       umschalten lassen
 *   <li>zur Verkn�pfung von PMWidgets besitzen diese Terminals, an
 *       die Connections andocken k�nnen
 * </ul>
 *
 * @version $Revision: 1.38 $
 **/
public abstract class PMWidget extends LabeledWidget {
    private static final int WIDTH_0 = 40;
    private static final int HEIGHT_0 = 30;
    private static final int WIDTH_1 = 60;
    private static final int HEIGHT_1 = 45;
    private static final int WIDTH_2 = 80;
    private static final int HEIGHT_2 = 60;

    public final static String INPUT_PREFIX = "in";
    public final static String OUTPUT_PREFIX = "out";

    public final static String ATTR_DESCRIPTION = "description";
    public final static String ATTR_FORMULA = "formula";
    public final static String ATTR_SYMBOL_SIZE = "symbolSize";
    public final static String ATTR_MEASURE_TYPE = "measureType";
    public final static String ATTR_VOLTAGE = "voltage";
    public final static String ATTR_CHANNEL = "channel";
    public final static String ATTR_CONDITION = "condition";
    public final static String ATTR_START = "start";
    public final static String ATTR_TRIGGER_CONDITION = "triggerCondition";
    public final static String ATTR_TRIGGER_NUMBER = "triggerNumber";
    public final static String ATTR_TRIGGER_KEY = "triggerKey";
    public final static String ATTR_RELAIS = "relais";
    public final static String ATTR_RELAIS_CONDITION = "relaisCondition";
    public final static String ATTR_RELAIS_SORTENGINE = "relaisSortEngine";
    public final static String ATTR_ANIMATION_VISIBLE = "animationVisible";
    
    //  F�r PMMeasureWidget
    public final static String ATTR_MEASURE_CHANNEL = "measleChannel";
    public final static String ATTR_GUI_ELEMENT = "guiElement";

    // Einstellungen der Wert�bernahme
    public final static String ATTR_ADOPT_IN = "adoptIn";
    public final static String ATTR_ADOPT_OUT = "adoptOut";
    public final static String ATTR_ADOPT_MODE = "adoptMode";
    public final static String ATTR_ADOPT_TRIGGER = "adoptTrigger";
    public final static String ATTR_ADOPT_CONDITION = "adoptCondition";

    public PMWidget() {
        this( null );
    }

    public PMWidget( WidgetModel model ) {
        super( model );
    }

    public String getPreferredPanelID() {
        return "PM";
    }

    /**
     * Initialisiert ein leeres Model, das noch nicht im Document eingef�gt
     * wurde:
     * - Formel wird auf "0" gesetzt
     * - Sichtbarkeit in der Animation wird gesetzt
     *
     * @param wm das WidgetModel, das initialisiert werden soll
     * @param pos die linke obere Ecke des Bereiches, den das Widget belegen
     *        soll
     * @param size die Ausdehnung des Widgets
     **/
    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
        super.initializeModel( wm , pos, size ) ;
        wm.setString( PMWidget.ATTR_FORMULA , "0" ) ;
        wm.setInt( PMWidget.ATTR_ANIMATION_VISIBLE , 1 ) ;
    }

    public WidgetModifier getMoveModifier() {
        return new PMWidgetModifier( this );
    }

    public WidgetModifier getResizeModifier() {
        return getMoveModifier();
    }

    public WidgetModifier getRotateModifier() {
        return null;
    }

    protected void update( Observable o ) {
        super.update( o );
        String toolTip = model.getDisplayName();
        if ( toolTip!=getToolTipText() )
            setToolTipText( toolTip );
    }

    protected String provideLabelText( int position ) {
        if ( position==TOP ) {
            String label = model.getString( ATTR_TOP_LABEL, null );
            if ( label==null )
                label = model.getString( ATTR_DESCRIPTION, null );
            if ( label==null )
                label = getDisplayName();
            return label;
        } else
            return super.provideLabelText( position );
    }

    public void paint( Graphics g ) {
        super.paint( g );
        paintTerminals( g );
    }

    protected void paintBackground( Graphics g ) {
    }

    protected void paintBorder( Graphics g ) {
    }

    protected void paintTerminals( Graphics g ) {
        Iterator i = model.getIterator();

        while ( i.hasNext() ) {
            String key = (String)i.next();
            if ( key.startsWith( OUTPUT_PREFIX ) ) {
                Point2D p = getTerminal( key );
                if ( p!=null )
                    paintOutputTerminal( g,
                            new Rectangle( (int)(p.getX()-getX()-2),
                                           (int)(p.getY()-getY()-2),
                                           4, 4 ) );
            } else if ( key.startsWith( INPUT_PREFIX ) ) {
                Point2D p = getTerminal( key );
                if ( p!=null )
                    paintInputTerminal( g,
                            new Rectangle( (int)(p.getX()-getX()-2),
                                           (int)(p.getY()-getY()-2),
                                           4, 4 ) );
            }
        }
    }

    protected void paintInputTerminal( Graphics g, Rectangle r ) {
        g.setColor( Color.red );
        g.fillRect( r.x, r.y, r.width, r.height );
    }

    protected void paintOutputTerminal( Graphics g, Rectangle r ) {
        g.setColor( Color.green );
        g.fillRect( r.x, r.y, r.width, r.height );
    }

    public ControlStrategy getControl() {
        return new PMWidgetControl();
    }

    public boolean isResizeable() {
        return false;
    }

    public ContextMenu getContextMenu() {
        ContextMenu m = super.getContextMenu();
        ContextSubmenu sm = new ContextSubmenu( m, LT( "Size..." ) );
        sm.add( LT( "Small" ), new SetPMWidgetSizeAction(),
                new Integer( 0 ) );
        sm.add( LT( "Middle" ), new SetPMWidgetSizeAction(),
                new Integer( 1 ) );
        sm.add( LT( "Large" ), new SetPMWidgetSizeAction(),
                new Integer( 2 ) );
        m.add( sm );
        m.add( LT( "Color..." ), new ChangeColorAction() );
        return m;
    }

    protected void appendPropertyMenuEntry( ContextMenu menu ) {
        menu.add( LT( "Properties..." ), new PMDialogAction() );
    }

    protected ContextSubmenu getLabelSubMenu( ContextMenu m ) {
        return null;
    }
/*
    public boolean hasPropertyDialog() {
        return false;
    }
*/
    public JMenu getGroupsSubMenu() {
        return null;
    }

    public Dimension getPreferredSize( int size ) {
        switch ( size ) {
        case 1: return new Dimension( WIDTH_1, HEIGHT_1 );
        case 2: return new Dimension( WIDTH_2, HEIGHT_2 );
        }
        return new Dimension( WIDTH_0, HEIGHT_0 );
    }

    protected void setup() {
        createTerminals();
    }

    public Point getTerminal( String name ) {
        Point p;
        Object o = model.get( name );
        if ( o!=null && (o instanceof Point2D) ) {
            Point2D p2d = (Point2D)o;
            p = new Point( (int)(getX()+p2d.getX()*getWidth()),
                           (int)(getY()+p2d.getY()*getHeight()) );
        } else
            p = null;
        return p;
    }

    protected String findNearestTerminal( String prefix, Point pos ) {
        String nearest = null;
        double dist = -1;
        Point abspos = new Point( (int)(pos.getX()+getX()),
                                  (int)(pos.getY()+getY()) );

        Iterator i = model.getIterator();

        while ( i.hasNext() ) {
            String key = (String)i.next();
            if ( key.startsWith( prefix ) ) {
                Point2D p = getTerminal( key );
                if ( p!=null ) {
                    double d = p.distance( abspos );
                    if ( dist<0 || dist>d ) {
                        dist = d;
                        nearest = key;
                    }
                }
            }
        }

        return nearest;
    }

    public String getTerminalAt( Point pos ) {
        Point abspos = new Point( (int)(pos.getX()+getX()),
                                  (int)(pos.getY()+getY()) );
        String in = findNearestTerminal( INPUT_PREFIX, pos );
        String out = findNearestTerminal( OUTPUT_PREFIX, pos );
        Point pin = getTerminal( in );
        Point pout = getTerminal( out );
        if ( pin==null && pout==null )
            return null;
        else if ( pin==null && pout!=null )
            return out;
        else if ( pin!=null && pout==null )
            return in;
        else {
            double din = abspos.distance( pin );
            double dout = abspos.distance( pout );
            return din<dout?in:out;
        }
    }

    public String getInputTerminalAt( Point pos ) {
        return findNearestTerminal( INPUT_PREFIX, pos );
    }

    public String getOutputTerminalAt( Point pos ) {
        return findNearestTerminal( OUTPUT_PREFIX, pos );
    }

    public boolean isInputTerminal( String name ) {
        return name!=null?name.startsWith( INPUT_PREFIX ):false;
    }

    public boolean isOutputTerminal( String name ) {
        return name!=null?name.startsWith( OUTPUT_PREFIX ):false;
    }

    protected void createTerminals() {
        model.beginTransaction();
        if ( model.get( INPUT_PREFIX+"0" )==null )
            model.put( INPUT_PREFIX+"0", new Point2D.Double( 0.0, 0.5 ) );
        if ( model.get( OUTPUT_PREFIX+"0" )==null )
            model.put( OUTPUT_PREFIX+"0", new Point2D.Double( 1.0, 0.5 ) );
        model.endTransaction();
    }
}
