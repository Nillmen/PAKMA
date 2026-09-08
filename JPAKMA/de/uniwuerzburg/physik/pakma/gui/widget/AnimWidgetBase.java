package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.Color;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.Point;
import java.awt.Rectangle;
import java.awt.RenderingHints;
import java.awt.geom.Point2D;
import java.util.Observable;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;

/**
 * AnimWidgetBase ist die Basisklasse aller Widgets
 * des grafischen Editors (Animationseditor) und implementiert
 * Grundfunktionen wie AntiAliasing und Andockpunkte (Terminals).
 *
 * Bekannte Nachkommen sind TransformableWidgetBase und ArrowWidget.
 *
 *
 * @version $Revision: 1.28 $
 **/

public abstract class AnimWidgetBase extends Widget implements Subscriber {
    private final static boolean DEBUG = false;
    private final static boolean LISTEN_TO_COORDSYS = false;
    protected boolean terminalsVisible = false;
    public final static Color TERMINAL_COLOR = Color.green;
    public final static int TERMINAL_VISIBLE_RADIUS  = 4;
    public final static int TERMINAL_INVISIBLE_RADIUS = 8;
    public final static String TARGET_CENTER = "$center$";
    public final static String ATTR_COORDSYS = "coordsys";
    public final static String ATTR_COORDSYS_IDX = "coordsysidx";
    private String coordKey = null;
    private Model coordModel = null;

    public AnimWidgetBase() {
        super();
    }

    public void notificationEvent( Object source, String notification, Object data ) {
        if ( coordModel!=source )
            return;
        // Koordinatensystem hat sich ge�ndert... wat nu?
    }

    public AnimWidgetBase( WidgetModel model ) {
        this( model, 0, 0, 0, 0 );
    }

    public AnimWidgetBase( WidgetModel model, int x, int y, int w, int h ) {
        super( model );
        super.setBounds( x, y, w, h );
    }

    //Farbe fuer alle Animationsobjekte:
    public Color getPreferredColor() {
        return Color.blue;
    }

    public ActionStrategy getChangeColorAction() {
        return new DialogColorAction( model );
    }

    public PropertyDialogSheet getColorDialogSheet( PropertyDialog pd ) {
        return new FarbDialogSheet( pd, LT( "Color" ) );
    }

    public void paint( Graphics g ) {
        super.paint( g );
        if ( terminalsVisible )
            paintTerminals( g );
    }

    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
        super.initializeModel( wm, pos, size );
    }

    private void setCoordSystem( String name ) {
        if ( LISTEN_TO_COORDSYS && coordModel!=null ) {
            coordModel.deleteObserver( this );
            coordModel = null;
        }
        coordKey = name;
        Model newCoordModel = getDocument().get( name );
        if ( LISTEN_TO_COORDSYS && newCoordModel!=null )
            newCoordModel.addObserver( this );
        
        if ( newCoordModel!=null && coordModel==null )
            NotificationCenter.sharedCenter().subscribe( this, CoordinateWidget.MSG_COORD_SYSTEM_UPDATE );
        else if ( newCoordModel==null && coordModel!=null )
            NotificationCenter.sharedCenter().unsubscribe( this, CoordinateWidget.MSG_COORD_SYSTEM_UPDATE );

        coordModel = newCoordModel;
    }
    
    protected void finalize() throws Throwable {
        super.finalize();
        setCoordSystem( null );
    }
    
    protected void update( Observable o ) {
        if ( DEBUG )
            System.out.println( "AnimWidgetBase.update: "+getDisplayName() );
        super.update( o );
        terminalsVisible = false;
        String cs = model.getString( ATTR_COORDSYS );
        if ( cs!=coordKey )
            setCoordSystem( cs );
    }

    public ContextMenu getContextMenu() {
        ContextMenu m = super.getContextMenu();
        m.addCheckBox( LT( "Stamp it" ), WidgetModel.ATTR_STAMP );
        return m;
    }

    public PropertyDialog createPropertyDialog() {
        Model model = getModel();
        PropertyDialog pd = super.createPropertyDialog();
        if ( pd == null )
            pd = new PropertyDialog( model );
        PropertyDialogSheet coordsys = new CoordinateSystemSheet( pd, LT( "Coordinate system" ) );
        pd.addSheet( coordsys );

        return pd;
    }

    /**
     *  Zeichnet die Andockpunkte (Terminals)
     **/
    public void paintTerminals( Graphics g ) {
    	if ( !isDesignMode() )
            return;
    	g.setColor( TERMINAL_COLOR );
    	Graphics2D g2d = (Graphics2D) g;
        if ( isAntiAliased ) {
            g2d.setRenderingHint( RenderingHints.KEY_ANTIALIASING,
                                  RenderingHints.VALUE_ANTIALIAS_ON );
        }
        //Mittelpunkt als Terminal:
    	int d = TERMINAL_VISIBLE_RADIUS;
    	Point pt = getCenter();
    	if ( pt!=null )
            g2d.fillOval( (int)(pt.getX() - getX() - d),
                          (int)(pt.getY() - getY() - d),
                          2*d, 2*d );
    }

    public void setTerminalsVisible( boolean b ) {
        terminalsVisible = b;
    }

    public boolean getTerminalsVisible() {
        return terminalsVisible;
    }

    /**
     * Gibt - falls vorhanden - den Namen des Terminalpunkts zur�ck,
     * der sich im Gebiet TERMINAL_INVISIBLE_RADIUS um (x,y) befindet,
     * ansonsten null.
     **/
    public String getTerminalName( int x, int y ) {
    	int d = TERMINAL_INVISIBLE_RADIUS;
    	Rectangle rect = new Rectangle( x-d, y-d, 2*d, 2*d );
    	//Mittelpunkt als Terminal:
    	if ( rect.contains( getCenter() ) )
            return new String( TARGET_CENTER );
        return null;
    }

    /**
     * Gibt - falls vorhanden - den Namen des Terminalpunkts zur�ck,
     * der sich im Abstand TERMINAL_RADIUS2 von (x,y) befindet,
     * ansonsten null.
     * x,y sind Absolutkoordinaten.
     **/
    public String getTerminalName( Point pt ) {
        return getTerminalName( (int) pt.getX(), (int) pt.getY() );
    }

    /**
     * Gibt den Terminalpunkt zur�ck, der durch den Namen
     * <code>terminalName</code> beschrieben wird.
     *
     * @see #getTerminalName()
     **/
    public Point2D getTerminalPoint( String terminalName ) {
    	if ( terminalName.equals( TARGET_CENTER ) )
            return getCenter();
    	else
            return model.getPoint( terminalName );
    }

    /**
     * Gibt den Mittelpunkt in Absolutkoordinaten zur�ck.
     **/
    public Point getCenter() {
    	return new Point( (int)(getX() + getWidth()/2),
                          (int)(getY() + getHeight()/2) );
    }
    
    //Berechnet aus den Daten des models den Mittelpunkt (x,y)
    public Point2D getCenterFromModel( WidgetModel wm ) {
        int x = wm.getInt( WidgetModel.ATTR_X );
        int y = wm.getInt( WidgetModel.ATTR_Y );
        int w = wm.getInt( WidgetModel.ATTR_WIDTH );
        int h = wm.getInt( WidgetModel.ATTR_HEIGHT );
        return new Point2D.Double( x + w / 2, y + h / 2 );
    }

    //Berechnet aus den Daten des models die Seitenl�ngen (w,h)
    public Point2D getBoundsFromModel( WidgetModel wm ) {
        int w = wm.getInt( WidgetModel.ATTR_WIDTH );
        int h = wm.getInt( WidgetModel.ATTR_HEIGHT );
        return new Point2D.Double( w, h );
    }
    
    /**
    * Generiert den PASCL-Befehl <code>setColor()</code>
    */
    protected String getColorScript(WidgetModel wm) {
        if ( wm == null )
            return null;
        String sr = wm.getString( FarbDialogSheet.ATTR_TERM_COLOR_R );
        String sg = wm.getString( FarbDialogSheet.ATTR_TERM_COLOR_G );
        String sb = wm.getString( FarbDialogSheet.ATTR_TERM_COLOR_B );
        String sa = wm.getString( FarbDialogSheet.ATTR_TERM_COLOR_ALPHA );
        boolean br = ( sr==null ) || ( sr.equals("") );
        boolean bg = ( sg==null ) || ( sg.equals("") );
        boolean bb = ( sb==null ) || ( sb.equals("") );
        boolean ba = ( sa==null ) || ( sa.equals("") );
        if ( br && bg && bb && ba )
            return null;
        Color c = wm.getColor( WidgetModel.ATTR_COLOR );
        if ( br )
            sr = String.valueOf( c.getRed() );
        if ( bg )
            sg = String.valueOf( c.getGreen() );
        if ( bb )
            sb = String.valueOf( c.getBlue() );
        if ( ba )
            sa = String.valueOf( c.getAlpha() );
        String script = new String();
        script += "<"+wm.getName()+">.";
        script += "setColor";
        script += "("+sr+","+sg+","+sb+","+sa+");";
        return script;
    }
}
