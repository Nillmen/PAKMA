package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.FontMetrics;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.Point;
import java.awt.Shape;
import java.awt.geom.GeneralPath;
import java.util.Observable;
import java.util.Vector;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;

/**
 * CoordinateWidget
 *
 * @version $Revision: 1.17 $
 * @see Widget
 **/
public class CoordinateWidget extends Widget implements DesignTool, CoordinateSystem {
    public final static boolean DEBUG = true;
    public final static String MSG_COORD_SYSTEM_UPDATE = "msgCoordSystemChanged";

    public final static String ATTR_XRANGE = "xrange";
    public final static String ATTR_YRANGE = "yrange";
    public final static String ATTR_XDIRECTION = "xdirection";
    public final static String ATTR_YDIRECTION = "ydirection";
    public final static String ATTR_XACTIVE = WidgetModel.TEMP_PREFIX + "xactive";
    public final static String ATTR_YACTIVE = WidgetModel.TEMP_PREFIX + "yactive";
    private final static int XPOS_LEFT = 0;
    private final static int XPOS_MIDDLE = 1;
    private final static int XPOS_RIGHT = 2;
    private final static int YPOS_TOP = 0;
    private final static int YPOS_MIDDLE = 1;
    private final static int YPOS_BOTTOM = 2;
    public final static int VALUE_XDIRECTION_LEFT = 0;
    public final static int VALUE_XDIRECTION_RIGHT = 1;
    public final static int VALUE_YDIRECTION_UP = 0;
    public final static int VALUE_YDIRECTION_DOWN = 1;
    public final static int DASH_LENGTH = 3;
    public final static int X_MARGIN = 5;
    public final static int Y_MARGIN = 5;
    //Die DASH_MARGINS sind unabhaengig von MARGIN und
    //sollten gleich gross sein, da sonst bei gleichen
    //Werten von xrange und yrange die x- und y-Skalierung
    //unterschiedlich ist.
    public final static int DASH_X_MARGIN = 23;
    public final static int DASH_Y_MARGIN = 23;
    
    private double xrange;
    private double yrange;
    private int xdir;
    private int ydir;
    private boolean xactive;
    private boolean yactive;

    public CoordinateWidget() {
        super();
    }

    public CoordinateWidget( WidgetModel model ) {
        super( model );
    }
    
    public Color getPreferredColor() {
        return new Color( 0, 160, 0 );
    }

    public Dimension getPreferredSize( int size ) {
        return new Dimension( 100, 100 );
    }
    
    public Dimension getMinimumSize() {
        return new Dimension( 80, 80 );
    }

    public Vector getCoordinateSystems( WidgetModel wm ) {
        Vector v = new Vector();
        v.add( wm.getName() );
        return v;
    }

    public PropertyDialog createPropertyDialog() {
        Model model = getModel();
        PropertyDialog pd = super.createPropertyDialog();
        if (pd == null)
            pd = new PropertyDialog(model);
        PropertyDialogSheet s = new CoordinateWidgetSheet(pd, LT("Axes"));
        pd.addSheet(s, PropertyDialog.FRONT);
        return pd;
    }

    public WidgetModifier getResizeModifier() {
        return new ResizeWidgetCenterModifier( this );
    }
    
    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
    	super.initializeModel( wm, pos, size );
    	wm.setDouble( ATTR_XRANGE, 25 );
    	wm.setDouble( ATTR_YRANGE, 25 );
    	wm.setInt( ATTR_XDIRECTION, VALUE_XDIRECTION_RIGHT );
    	wm.setInt( ATTR_YDIRECTION, VALUE_YDIRECTION_UP );
    }

    public void paintComponent( Graphics g ) {
        super.paintComponent( g );
        Graphics2D g2d = (Graphics2D) g;
        g2d.setColor( Color.black );
        g2d.drawRect( 0, 0, getWidth() - 1, getHeight() - 1 );
        g2d.setColor( color );
        Shape shape;
        shape = getCoordinateSystem();
        if ( shape!=null )
            g2d.fill( shape );
        paintXAxisLabel( g2d );
        paintYAxisLabel( g2d );
        if ( xactive || yactive ) {
            g2d.setColor( getHintColor( ) );
            if ( xactive ) {
                shape = getXRangeShape( YPOS_MIDDLE );
                if ( shape!=null )
                    g2d.fill( shape );
            } else if ( yactive ) {
                shape = getYRangeShape( XPOS_MIDDLE );
                if ( shape!=null )
                    g2d.fill( shape );
            }
        }
    }
    
    private void paintXAxisLabel( Graphics2D g2d ) {
    	float y = getYMargin( YPOS_MIDDLE );
    	int minpos = XPOS_LEFT;
    	int maxpos = XPOS_RIGHT;
        if ( xdir==VALUE_XDIRECTION_LEFT ) {
            minpos = getInvertXPos( minpos );
            maxpos = getInvertXPos( maxpos );
        }
        g2d.setColor( Color.black );
        Dimension d = getFontDimension( g2d, String.valueOf( xrange ) );
        g2d.drawString( String.valueOf( -xrange ),
                        (float) ( getXMargin( minpos ) - d.getWidth() / 2 ),
                        (float) ( y + d.getHeight() ) );
        g2d.drawString( String.valueOf( xrange ),
                        (float) ( getXMargin( maxpos ) - d.getWidth() / 2 ),
                        (float) ( y + d.getHeight() ) );
    }

    protected void paintBackground( Graphics g ) {
    }
    
    private void paintYAxisLabel( Graphics2D g2d ) {
    	float x = getXMargin( XPOS_MIDDLE ) + DASH_LENGTH;
        int minpos = YPOS_TOP;
        int maxpos = YPOS_BOTTOM;
        if ( ydir==VALUE_YDIRECTION_UP ) {
            minpos = getInvertYPos( minpos );
            maxpos = getInvertYPos( maxpos );
        }
        g2d.setColor( Color.black );
        Dimension d = getFontDimension( g2d, String.valueOf( yrange ) );
        g2d.drawString( String.valueOf( -yrange ), x + DASH_LENGTH,
                        (float) ( getYMargin( minpos ) + d.getHeight() / 2 - DASH_LENGTH ) );
        g2d.drawString( String.valueOf( yrange ), x + DASH_LENGTH,
                        (float) ( getYMargin( maxpos ) + d.getHeight() / 2 - DASH_LENGTH ) );
    }

    protected void update( Observable o ) {
        super.update( o );
        xrange = model.getDouble( ATTR_XRANGE, 100 );
        yrange = model.getDouble( ATTR_YRANGE, 100 );
        xdir = model.getInt( ATTR_XDIRECTION, 0 );
        ydir = model.getInt( ATTR_YDIRECTION, 0 );
        xactive = model.getInt( ATTR_XACTIVE )==1;
        yactive = model.getInt( ATTR_YACTIVE )==1;
        NotificationCenter.sharedCenter().publish( model,
                                                   MSG_COORD_SYSTEM_UPDATE,
                                                   null );
    }
    
    private Shape getCoordinateSystem() {
        GeneralPath path = new GeneralPath();
        path.append( getXAxis( YPOS_MIDDLE ), false );
        path.append( getYAxis( XPOS_MIDDLE ), false );
    	return getStroke().createStrokedShape( path );
    }
    
    private Shape getXAxis( int ypos ) {
        GeneralPath path = new GeneralPath();
        float y = getYMargin( ypos );
        float xl = (float) X_MARGIN;
    	float xr = (float) ( getWidth() - X_MARGIN );
        path.moveTo( xl, y );
        path.lineTo( xr, y );
        if ( xdir==VALUE_XDIRECTION_LEFT )
            path.append( getLeftArrow( xl, y ) ,false );
        if ( xdir==VALUE_XDIRECTION_RIGHT )
            path.append( getRightArrow( xr, y ) ,false );
    	path.moveTo( getXMargin( XPOS_LEFT ), y - DASH_LENGTH );
    	path.lineTo( getXMargin( XPOS_LEFT ), y + DASH_LENGTH );
    	path.moveTo( getXMargin( XPOS_RIGHT ), y - DASH_LENGTH );
    	path.lineTo( getXMargin( XPOS_RIGHT ), y + DASH_LENGTH );
    	return path;
    }

    private Shape getYAxis( int xpos ) {
        GeneralPath path = new GeneralPath();
        float x = getXMargin( xpos );
        float yu = (float) ( getHeight() - Y_MARGIN );
        float yo = (float) Y_MARGIN;
        path.moveTo( x, yu );
        path.lineTo( x, yo );
        if ( ydir==VALUE_YDIRECTION_UP )
            path.append( getUpArrow( x, yo ) ,false );
    	if ( ydir==VALUE_YDIRECTION_DOWN )
            path.append( getDownArrow( x, yu ) ,false );
    	path.moveTo( x - DASH_LENGTH, getYMargin( YPOS_TOP ) );
    	path.lineTo( x + DASH_LENGTH, getYMargin( YPOS_TOP ) );
    	path.moveTo( x - DASH_LENGTH, getYMargin( YPOS_BOTTOM ) );
    	path.lineTo( x + DASH_LENGTH, getYMargin( YPOS_BOTTOM ) );
    	return path;
    }

    private Shape getXRangeShape( int ypos ) {
    	GeneralPath path = new GeneralPath();
    	float y = getYMargin( ypos );
        float xm = (float) ( getWidth() / 2 );
        float xa;
    	if ( xdir==VALUE_XDIRECTION_LEFT )
            xa = (float) DASH_X_MARGIN;
        else
            xa = (float) ( getWidth() - DASH_X_MARGIN );
        path.moveTo( xa, y );
        path.lineTo( xm, y );
        return getStroke().createStrokedShape( path );
    }

    private Shape getYRangeShape( int xpos ) {
        GeneralPath path = new GeneralPath();
        float x = getXMargin( xpos );
        float ym = (float) ( getHeight() / 2 );
        float ya;
        if ( ydir==VALUE_YDIRECTION_UP )
            ya = (float) DASH_Y_MARGIN;
        else
            ya = (float) ( getHeight() - DASH_Y_MARGIN );
        path.moveTo( x, ya );
        path.lineTo( x, ym );
        return getStroke().createStrokedShape( path );
    }

    private Shape getLeftArrow( float x, float y ) {
        GeneralPath path = new GeneralPath();
        path.moveTo( x, y );
        path.lineTo( x + 5, y - 5 );
        path.moveTo( x, y );
        path.lineTo( x + 5, y + 5 );
        return path;
    }

    private Shape getRightArrow( float x, float y ) {
        GeneralPath path = new GeneralPath();
        path.moveTo( x, y );
        path.lineTo( x - 5, y - 5 );
        path.moveTo( x, y );
        path.lineTo( x - 5, y + 5 );
        return path;
    }

    private Shape getUpArrow( float x, float y ) {
        GeneralPath path = new GeneralPath();
        path.moveTo( x, y );
        path.lineTo( x - 5, y + 5 );
        path.moveTo( x, y );
        path.lineTo( x + 5, y + 5 );
        return path;
    }
    
    private Shape getDownArrow( float x, float y ) {
        GeneralPath path = new GeneralPath();
        path.moveTo( x, y );
        path.lineTo( x - 5, y - 5 );
        path.moveTo( x, y );
        path.lineTo( x + 5, y - 5 );
        return path;
    }
    
    private BasicStroke getStroke() {
        return new BasicStroke( 2, BasicStroke.CAP_SQUARE, BasicStroke.JOIN_BEVEL );
    }

    private float getXMargin( int xpos ) {
    	float x;
        switch ( xpos ) {
            case XPOS_LEFT: x = (float) DASH_X_MARGIN; break;
            case XPOS_RIGHT: x = (float) ( getWidth() - DASH_X_MARGIN ); break;
            default: x = (float) ( getWidth() / 2 );
        }
        return x;
    }

    private float getYMargin( int ypos ) {
        float y;
        switch ( ypos ) {
            case YPOS_TOP: y = (float) ( DASH_Y_MARGIN ); break;
            case YPOS_BOTTOM: y = (float) ( getHeight() - DASH_Y_MARGIN ); break;
            default: y = (float) ( getHeight() / 2 );
        }
        return y;
    }
    
    private int getInvertXPos( int xpos ) {
        int x;
        switch ( xpos ) {
            case XPOS_LEFT: x = XPOS_RIGHT; break;
            case XPOS_RIGHT: x = XPOS_LEFT; break;
            default: x = XPOS_MIDDLE;
        }
        return x;
    }

    private int getInvertYPos( int ypos ) {
        int y;
        switch ( ypos ) {
            case YPOS_TOP: y = YPOS_BOTTOM; break;
            case YPOS_BOTTOM: y = YPOS_TOP; break;
            default: y = YPOS_MIDDLE;
        }
        return y;
    }

    private Dimension getFontDimension( Graphics g, String s ) {
        if ( g==null )
            return new Dimension( 0, 0 );
        FontMetrics fm = g.getFontMetrics();
        int w = fm.stringWidth( s );
        int h = (int) fm.getLineMetrics( s, g ).getHeight();
        return new Dimension( w, h );
    }

    private Color getInverseColor( Color c ) {
    	int r = c.getRed();
        int g = c.getGreen();
        int b = c.getBlue();
        return new Color( 255-r, 255-g, 255-b, 255 );
    }
     
    private Color getHintColor( ) {
        int r = color.getRed();
        if ( r<200 )
            return Color.red;
        else
            return getInverseColor( color );
    } 
}
