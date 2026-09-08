package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.geom.Point2D;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.*;


interface CoordTransIf {
    public double getXRange();
    public double getYRange();
    public double getXScreen();
    public double getYScreen();
    public double getXCenter();
    public double getYCenter();
    public Point2D convertToScreen( Point2D point );
    public Point2D convertFromScreen( Point2D point );
    public double convertXLengthToScreen( double xlength );
    public double convertYLengthToScreen( double ylength );
    public double convertXLengthFromScreen( double xlength );
    public double convertYLengthFromScreen( double ylength );
}

class CoordTrans implements CoordTransIf {
    public WidgetModel getModel() {
        return null;
    }

    public double getXRange() {
        return 100.0;
    }
    
    public double getYRange() {
        return 100.0;
    }
    
    public double getXScreen() {
        return 100.0;
    }
    
    public double getYScreen() {
        return 100.0;
    }
    
    public double getXCenter() {
        return 100.0;
    }
    
    public double getYCenter() {
        return 100.0;
    }    
    
    // ----------------------------------------------------------------
    
    /**
     * Konvertiert einen Punkt vom Koordinatensystem des
     * CoordinateWidget mit dem Model <code>wm</code>
     * in das Bildschirmkoordinatensystem.
     **/
    public Point2D convertToScreen( Point2D point ) {
        double px = point.getX();
        double py = point.getY();
        double xrange = getXRange();
        double yrange = getYRange();
    	double xscreen = getXScreen();
        double yscreen = getYScreen();
        if ( xrange!=0 )
            px = px * xscreen / xrange;
    	if ( yrange!=0 )
            py = py * yscreen / yrange;
    	px = px + getXCenter();
    	py = py + getYCenter();
    	return new Point2D.Double( px, py );
    }
    
    /**
     * Konvertiert einen Punkt vom Bildschirmkoordinatensystem
     * in das Koordinatensystem des CoordinateWidget
     * mit dem Model <code>wm</code>.
     **/
    public Point2D convertFromScreen( Point2D point ) {
    	double px = point.getX();
    	double py = point.getY();
    	double xrange = getXRange();
    	double yrange = getYRange();
    	double xscreen = getXScreen();
    	double yscreen = getYScreen();
    	px = px - getXCenter();
    	py = py - getYCenter();
    	if ( xscreen!=0 )
            px = px * xrange / xscreen;
    	if ( yscreen!=0 )
            py = py * yrange / yscreen;
    	return new Point2D.Double( px, py );
    }

    /**
     * Konvertiert eine Strecke
     */
    public double convertXLengthToScreen( double xlength ) {
        double xrange = getXRange();
        double xscreen = getXScreen();
        if ( xrange!=0 )
            return xlength * xscreen / xrange;
        else
            return 0.0;
    }

    /**
     * Konvertiert eine Strecke
     */
    public double convertYLengthToScreen( double ylength ) {
    	double yrange = getYRange();
    	double yscreen = getYScreen();
    	if ( yrange!=0 )
            return ylength * yscreen / yrange;
    	else
            return 0.0;
    }

    /**
     * Konvertiert eine Strecke
     */
    public double convertXLengthFromScreen( double xlength ) {
    	double xrange = getXRange();
    	double xscreen = getXScreen();
    	if ( xscreen!=0 )
            return xlength * xrange / xscreen;
    	else
            return 0.0;
    }

    /**
     * Konvertiert eine Strecke
     */
    public double convertYLengthFromScreen( double ylength ) {
        double yrange = getYRange();
        double yscreen = getYScreen();
        if ( yscreen!=0 )
            return ylength * yrange / yscreen;
    	else
            return 0.0;
    }
}

class CoordWidgetTrans extends CoordTrans {
    private WidgetModel wm;

    public CoordWidgetTrans( WidgetModel wm ) {
        this.wm = wm;
    }
        
    public WidgetModel getModel() {
        return wm;
    }

    public double getXRange() {
    	double d = wm.getDouble( CoordinateWidget.ATTR_XRANGE, 100 );
        if ( wm.getInt( CoordinateWidget.ATTR_XDIRECTION, 0 ) == CoordinateWidget.VALUE_XDIRECTION_LEFT )
            d = -d;
        return d;
    }
    
    public double getYRange() {
        double d = wm.getDouble( CoordinateWidget.ATTR_YRANGE, 100 );
        if ( wm.getInt( CoordinateWidget.ATTR_YDIRECTION, 0 ) == CoordinateWidget.VALUE_YDIRECTION_UP )
            d = -d;
        return d;
    }
    
    public double getXScreen() {
        return wm.getInt( WidgetModel.ATTR_WIDTH ) / 2 - CoordinateWidget.DASH_X_MARGIN;
    }
    
    public double getYScreen() {
    	return wm.getInt( WidgetModel.ATTR_HEIGHT ) / 2 - CoordinateWidget.DASH_Y_MARGIN;
    }
    
    public double getXCenter() {
    	return wm.getInt( WidgetModel.ATTR_X ) + wm.getInt( WidgetModel.ATTR_WIDTH ) / 2;
    }
    
    public double getYCenter() {
    	return wm.getInt( WidgetModel.ATTR_Y ) + wm.getInt( WidgetModel.ATTR_HEIGHT ) / 2;
    }    
}

class GraphWidgetTrans extends CoordTrans {
    private final static Point2D nixZero = new Point2D.Double( 0.0, 0.0 );
    private final static Point2D nix25 = new Point2D.Double( 25.0, 25.0 );
    private WidgetModel wm;
    private int scale = 0;
    private String attrZero, attr25;
    private Point2D pZero, p25;
    
    public GraphWidgetTrans( WidgetModel wm, int scale ) {
        this.wm = wm;
        this.scale = scale;
        attrZero = WidgetModel.TEMP_PREFIX+"scale"+scale+"_p0";
        attr25 = WidgetModel.TEMP_PREFIX+"scale"+scale+"_p25";
        getPoints();
    }

    private void getPoints() {
        try {
            pZero = (Point2D)wm.getSilent( attrZero, nixZero );
        } catch ( Exception e1 ) {
            pZero = nixZero;
        }
        try {
            p25 = (Point2D)wm.getSilent( attr25, nix25 );
        } catch ( Exception e2 ) {
            p25 = nix25;
        }
    }

    public double getXRange() {
        return 25.0;
    }
    
    public double getYRange() {
        return 25.0;
    }
    
    public double getXScreen() {
        return p25.getX()-pZero.getX();
    }
    
    public double getYScreen() {
        return -(p25.getY()-pZero.getY());
    }
    
    public double getXCenter() {
    	return pZero.getX();
    }
    
    public double getYCenter() {
    	return pZero.getY();
    }
}

/**
 * CoordinateTransform
 * Schnittstelle zwischen Commands und CoordinateWidget
 *
 * @see CoordinateWidget, TransformCoordinateCommandBase
 **/

public class CoordinateTransform implements CoordTransIf {
    private final static boolean DEBUG = false;
    private CoordTrans ct = null;
    private boolean transforms;
    private final static CoordTrans NULL_TRANS = new CoordTrans();

    public CoordinateTransform( WidgetModel model ) {
        this( model, AnimWidgetBase.ATTR_COORDSYS );
    }

    public CoordinateTransform( WidgetModel model, String coordAttr ) {
        WidgetModel coordModel = null;
        String coordName = null;

        if ( model!=null && coordAttr!=null ) {
            coordName = model.getString( coordAttr, null );
            if ( coordName!=null )
                coordModel = (WidgetModel)model.getDocument().get( coordName );
        }
        if ( coordModel==null ) {
            transforms = false;
            ct = NULL_TRANS;
        } else {
            transforms = true;
            if ( coordModel.getInt( GraphWidget.NUM_SCALES, -1 )>=0 )
                ct = new GraphWidgetTrans( coordModel, model.getInt( AnimWidgetBase.ATTR_COORDSYS_IDX, 0 ) );
            else
                ct = new CoordWidgetTrans( coordModel );
        }
        if ( DEBUG ) {
            System.out.println( "CoordinateTransform: "+coordName+" ("+transforms+")" );
        }
    }

    public boolean hasTransformation() {
        return transforms;
    }

//Absolute Transformationen:

    /**
     * Transformiert einen Punkt auf Bildschirmkoordinaten
     **/
    public Point2D transformToScreen( Point2D pt ) {
        if ( pt==null )
            return null;
        return transforms?convertToScreen( pt ):pt;
    }

    /**
     * Transformiert einen Punkt auf die Koordinaten des CoordinateWidgets
     **/
    public Point2D transformFromScreen( Point2D pt ) {
        if ( pt==null )
            return null;
        return transforms?convertFromScreen( pt ):pt;
    }

    /**
     * Transformiert einen Punkt auf Bildschirmkoordinaten
     **/
    public Point2D transformToScreen( double x, double y ) {
        return transformToScreen( new Point2D.Double( x, y ) );
    }

    /**
     * Transformiert einen Punkt auf die Koordinaten des CoordinateWidgets
     **/
    public Point2D transformFromScreen( double x, double y ) {
        return transformFromScreen( new Point2D.Double( x, y ) );
    }

//Relative Transformationen:

    /**
     * Transformiert eine Strecke auf Bildschirmkoordinaten
     **/
    public Point2D deltaTransformToScreen( Point2D pt ) {
        if ( pt==null )
            return null;
        if ( !transforms )
            return pt;
        double x = convertXLengthToScreen( pt.getX() );
        double y = convertYLengthToScreen( pt.getY() );
        return new Point2D.Double( x, y );
    }

    /**
     * Transformiert eine Strecke auf die Koordinaten des CoordinateWidgets
     **/
    public Point2D deltaTransformFromScreen( Point2D pt ) {
        if ( pt==null )
            return null;
        if ( !transforms )
            return pt;
        double x = convertXLengthFromScreen( pt.getX() );
        double y = convertYLengthFromScreen( pt.getY() );
        return new Point2D.Double( x, y );
    }

    /**
     * Transformiert eine Strecke auf Bildschirmkoordinaten
     **/
    public Point2D deltaTransformToScreen( double x, double y ) {
        return deltaTransformToScreen( new Point2D.Double( x, y ) );
    }

    /**
     * Transformiert eine Strecke auf die Koordinaten des CoordinateWidgets
     **/
    public Point2D deltaTransformFromScreen( double x, double y ) {
        return deltaTransformFromScreen( new Point2D.Double( x, y ) );
    }

//Polare Transformationen:

    /**
     * Transformiert eine in Polarkoordinaten gegebene Strecke
     * auf das Bildschirmkoordinatensystem und gibt eine in
     * Polarkoordinaten gegebene Strecke zur�ck.
     **/
    public Point2D polarTransformToScreen( Point2D pt ) {
        if ( pt==null )
            return null;
        return transforms?polarTransformToScreen( pt.getX(), pt.getY() ):pt;
    }

    /**
     * Transformiert eine in Polarkoordinaten gegebene Strecke
     * auf das Koordinatensystem des CoordinateWidgets und gibt
     * eine in Polarkoordinaten gegebene Strecke zur�ck.
     **/
    public Point2D polarTransformFromScreen( Point2D pt ) {
        if ( pt==null )
            return null;
        return transforms?polarTransformFromScreen( pt.getX(), pt.getY() ):pt;
    }

    /**
     * Transformiert eine in Polarkoordinaten gegebene Strecke
     * auf das Bildschirmkoordinatensystem und gibt eine in
     * Polarkoordinaten gegebene Strecke zur�ck.
     **/
    public Point2D polarTransformToScreen( double r, double phi ) {
        if ( !transforms )
            return new Point2D.Double( r, phi );
        Point2D pt = p2cTransformToScreen( r, phi );
        return cartesianToPolar( pt );
    }

    /**
     * Transformiert eine in Polarkoordinaten gegebene Strecke
     * auf das Koordinatensystem des CoordinateWidgets und gibt
     * eine in Polarkoordinaten gegebene Strecke zur�ck.
     **/
    public Point2D polarTransformFromScreen( double r, double phi ) {
        if ( !transforms )
            return new Point2D.Double( r, phi );
        Point2D pt = p2cTransformFromScreen( r, phi );
        return cartesianToPolar( pt );
    }

    /**
     * Transformiert eine in Polarkoordinaten gegebene Strecke
     * auf das Bildschirmkoordinatensystem und gibt eine in
     * kartesischen Koordinaten gegebene Strecke zur�ck.
     * p2c="polar to cartesian"
     **/
    public Point2D p2cTransformToScreen( Point2D pt ) {
        if ( pt==null )
            return null;
        return p2cTransformToScreen( pt.getX(), pt.getY() );
    }

    /**
     * Transformiert eine in Polarkoordinaten gegebene Strecke
     * auf das Koordinatensystem des CoordinateWidgets und gibt
     * eine in kartesischen Koordinaten gegebene Strecke zur�ck.
     * p2c="polar to cartesian"
     **/
    public Point2D p2cTransformFromScreen( Point2D pt ) {
        if ( pt==null )
            return null;
        return p2cTransformFromScreen( pt.getX(), pt.getY() );
    }

    /**
     * Transformiert eine in Polarkoordinaten gegebene Strecke
     * auf das Bildschirmkoordinatensystem und gibt eine in
     * kartesischen Koordinaten gegebene Strecke zur�ck.
     * p2c="polar to cartesian"
     **/
    public Point2D p2cTransformToScreen( double r, double phi ) {
        Point2D pt = polarToCartesian( r, phi );
        return transforms?deltaTransformToScreen( pt ):pt;
    }

    /**
     * Transformiert eine in Polarkoordinaten gegebene Strecke
     * auf das Koordinatensystem des CoordinateWidgets und gibt
     * eine in kartesischen Koordinaten gegebene Strecke zur�ck.
     * p2c="polar to cartesian"
     **/
    public Point2D p2cTransformFromScreen( double r, double phi ) {
        Point2D pt = polarToCartesian( r, phi );
        return transforms?deltaTransformFromScreen( pt ):pt;
    }

//Hilfstransformationen:

    public static Point2D polarToCartesian( Point2D pt ) {
        return polarToCartesian( pt.getX(), pt.getY() );
    }

    public static Point2D polarToCartesian( double r, double phi ) {
        return new Point2D.Double( r * Math.cos( phi ), /*-*/ r * Math.sin( phi ) );
    }

    public static Point2D cartesianToPolar( Point2D pt ) {
        return cartesianToPolar( pt.getX(), pt.getY() );
    }

    public static Point2D cartesianToPolar( double x, double y ) {
        double r = Math.sqrt( x * x + y * y );
        double phi = Math.atan2( y, x );
        return new Point2D.Double( r, phi );
    }

    // ----------------------------------------------------------------

    public double getXRange() {
        return ct.getXRange();
    }

    public double getYRange() {
        return ct.getYRange();
    }
    
    public double getXScreen() {
        return ct.getXScreen();
    }
    
    public double getYScreen() {
        return ct.getYScreen();
    }
    
    public double getXCenter() {
        return ct.getXCenter();
    }
    
    public double getYCenter() {
        return ct.getYCenter();
    }

    // ----------------------------------------------------------------

    /**
     * Konvertiert einen Punkt vom Koordinatensystem des
     * CoordinateWidget mit dem Model <code>wm</code>
     * in das Bildschirmkoordinatensystem.
     **/
    public Point2D convertToScreen( Point2D point ) {
        return ct.convertToScreen( point );
    }
    
    /**
     * Konvertiert einen Punkt vom Bildschirmkoordinatensystem
     * in das Koordinatensystem des CoordinateWidget
     * mit dem Model <code>wm</code>.
     **/
    public Point2D convertFromScreen( Point2D point ) {
        return ct.convertFromScreen( point );
    }
    
    /**
     * Konvertiert eine Strecke
     */
    public double convertXLengthToScreen( double xlength ) {
        return ct.convertXLengthToScreen( xlength );
    }
    
    /**
     * Konvertiert eine Strecke
     */
    public double convertYLengthToScreen( double ylength ) {
        return ct.convertYLengthToScreen( ylength );
    }
    
    /**
     * Konvertiert eine Strecke
     */
    public double convertXLengthFromScreen( double xlength ) {
        return ct.convertXLengthFromScreen( xlength );
    }
    
    /**
     * Konvertiert eine Strecke
     */
    public double convertYLengthFromScreen( double ylength ) {
        return ct.convertYLengthFromScreen( ylength );
    }
}
