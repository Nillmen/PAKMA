package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.Color;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.Point;
import java.awt.RenderingHints;
import java.awt.geom.AffineTransform;
import java.awt.geom.GeneralPath;
import java.awt.geom.Point2D;
import java.util.Observable;

import de.uniwuerzburg.physik.pakma.gui.Command;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;
import de.uniwuerzburg.physik.pakma.model.WidgetModel;


/**
 *
 * BorderWidget
 *
 * BorderWidget soll einen Rahmen bilden f�r alle transformierbaren Objekte,
 * die urspr�nglich einen rechteckigen Rahmen besitzen (RectWidget,
 * OvalWidget, ImageWidget, GraphWidget).
 *
 * BorderWidget ist also stets ein spezielles Polygon, und zwar ein
 * Parallelogramm.
 *
 * Aus dem Parallelogramm wird eine Transformation gewonnen, die so geartet
 * ist, dass ein urspr�nglich rechteckiges Objekt (z.B. ImageWidget) genau in
 * das Parallelogramm passt, wenn man es auf den mittels der Transformation
 * transformierten Graphic-Canvas zeichnet.
 *
 * Dies mag umst�ndlich erscheinen, da zwei Transformation berechnet werden -
 * eine f�r das Polygon selbst und eine f�r das z.B. Image. Diese beiden
 * Transformationen sind jedoch unterschiedlicher Art und erg�nzen sich zum
 * Endresultat.  Ausserdem ist dieser Weg nicht aufwendiger und sehr viel
 * �bersichtlicher, als direkt ausgehend vom rechteckigen Objekt die
 * kombinierte affine Transformation (aus Drehung, Dehnung, Verschiebung etc.)
 * zu berechnen.  Man siehe hierf�r fr�here Versionen.
 *
 * Achtung: Um ein Parallelogramm zu definieren, reichen eigentlich drei
 * Punkte aus (genauer zwei linear unabh�ngige Vektoren). Der vierte Punkt
 * k�nnte immer nur beim Zeichnen zum path dazu berechnet werden.  Momentan
 * wird jedoch das gesamte Parallelogramm im model gespeichert.  Eine
 * Ver�nderung einzelner Punkte 'von Hand' kann daher in einem falschen
 * Bounding-Rechteck resultieren (wenn die Punkte kein Parallelogramm mehr
 * bilden).
 *
 * Terminalpunkte f�r Pin: Mittelpunkt
 *
 * @author: Michael Suleder
 **/

public abstract class BorderWidget extends TransformWidgetBase {
    protected Color borderColor = Color.black;
    public final static String POINT_O = "p00";
    public final static String POINT_A = "p01";
    public final static String POINT_B = "p03";
    public final static String POINT_Z = "p02";

    public BorderWidget() {
        super();
    }

    public BorderWidget( WidgetModel model ) {
        super( model );
    }

    public Dimension getPreferredSize( int size ) {
    	return new Dimension( 50, 50 );
    }

    public ContextMenu getContextMenu() {
        ContextMenu m = super.getContextMenu();
        m.add( LT( "Shear") , new ShearWidgetAction() );
        return m;
    }

    protected void update( Observable o ) {
        super.update( o );
        borderColor = model.getColor( WidgetModel.ATTR_BORDER_COLOR, Color.black );
    }
    
    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
        super.initializeModel( wm, pos, size );
        if ( pos==null )
            pos = new Point( 0, 0 );
    	if ( size==null )
            size = getPreferredSize( 0 );
    	int x = pos.x;
    	int y = pos.y;
    	int w = size.width;
    	int h = size.height;
        wm.setInt( NUMBER_OF_POINTS, 4 );
        wm.setPoint( "p00", new Point2D.Double( x, y ) );
        wm.setPoint( "p01", new Point2D.Double( x+w, y ) );
        wm.setPoint( "p02", new Point2D.Double( x+w, y+h ) );
        wm.setPoint( "p03", new Point2D.Double( x, y+h ) );
        wm.setPoint( CENTER_OF_ROTATION, new Point2D.Double( x+w/2, y+h/2 ) );
    }

    public void paint( Graphics g ) {
    	Graphics2D g2d = (Graphics2D)g;
    	if ( isAntiAliased ) {
            g2d.setRenderingHint( RenderingHints.KEY_ANTIALIASING,
                                  RenderingHints.VALUE_ANTIALIAS_ON);
        }
    	AffineTransform preserved = g2d.getTransform();
    	g2d.transform( getPaintTransformation() );
    	paintWidget( g );
    	g2d.setTransform( preserved );
    	if ( terminalsVisible )
            paintTerminals( g );
    }

    public GeneralPath getPath() {
    	GeneralPath path = new GeneralPath();
    	if ( model.contains( NUMBER_OF_POINTS ) ) {
            path = super.getPath();
            path.closePath();
        } else {
            path.setWindingRule( getWindingRule() );
            int x = model.getInt( WidgetModel.ATTR_X );
            int y = model.getInt( WidgetModel.ATTR_Y );
            int w = model.getInt( WidgetModel.ATTR_WIDTH );
            int h = model.getInt( WidgetModel.ATTR_HEIGHT );
            path.moveTo( x, y );
            path.lineTo( x + w, y );
            path.lineTo( x + w, y + h );
            path.lineTo( x, y + h );
            path.closePath();
        }
        return path;
    }

    /**
     * Liefert die Seitenl�ngen des Parallelogramms aus dem model.  In
     * paint() wird dann ein rechteckiges Objekt der Gr��e
     * getPaintDimension() per Transformation in das Parallelogramm
     * �berf�hrt.
     **/
    public Point2D getPaintDimension() {
    	if ( model.contains( NUMBER_OF_POINTS ) ) {
            Point2D p0 = model.getPoint( POINT_O );
            Point2D pa = model.getPoint( POINT_A );
            Point2D pb = model.getPoint( POINT_B );
            double dax = pa.getX() - p0.getX();
            double day = pa.getY() - p0.getY();
            double dbx = pb.getX() - p0.getX();
            double dby = pb.getY() - p0.getY();
            return new Point2D.Double( Math.sqrt( dax * dax + day * day ),
                                       Math.sqrt( dbx * dbx + dby * dby ) );
    	} else {
            int w = model.getInt( WidgetModel.ATTR_WIDTH );
            int h = model.getInt( WidgetModel.ATTR_HEIGHT );
            return new Point( w, h );
        }
    }

    /**
     * Liefert die Transformation, der ein rechteckiges Objekt (der Gr��e
     * getPaintDimension()) untwerworfen werden muss, um genau in das
     * Parallelogramm gezeichnet zu werden.
     **/
    public AffineTransform getPaintTransformation() {
    	AffineTransform at = new AffineTransform();
    	double ax = getPaintDimension().getX();
    	double by = getPaintDimension().getY();
    	if ( model.contains( NUMBER_OF_POINTS ) && ax>0 && by>0 ) {
            Point2D p1 = model.getPoint( POINT_O );
            Point2D p2 = model.getPoint( POINT_A );
            double m00 = (p2.getX() - p1.getX()) / ax;
            double m10 = (p2.getY() - p1.getY()) / ax;
            p2 = model.getPoint( POINT_B );
            double m01 = (p2.getX() - p1.getX()) / by;
            double m11 = (p2.getY() - p1.getY()) / by;
            at.setTransform( m00, m10,
                             m01, m11,
                             p1.getX() - getX(), p1.getY() - getY() );
        }
    	return at;
    }

    public Point2D getCenterFromModel( WidgetModel wm ) {
        return super.getCenterFromModel( wm );
    }

    public Point2D getBoundsFromModel( WidgetModel wm ) {
        Point2D pO = wm.getPoint( "p00" );
    	Point2D pA = wm.getPoint( "p01" );
    	Point2D pB = wm.getPoint( "p03" );
        return new Point2D.Double( pA.distance( pO ), pB.distance( pO ) );
    }

    protected String getBoundsScript( WidgetModel wm ) {
        return super.getBoundsScript( wm );
    }

    public Command getMoveCommand( WidgetModel wm, double x, double y ) {
        return new AlternMoveTransformCommand( wm, x, y );
    }

    public Command getResizeCommand( WidgetModel wm, double w, double h ) {
        return new AlternResizeTransformCommand( wm, w, h );
    }

    public Command getRotateCommand( WidgetModel wm, double angle ) {
        return new RotateTransformWidgetCommand( wm, new Double( angle ) );
    }

    public Command getShearCommand( WidgetModel wm, double angle ) {
        return new AlternShearTransformCommand( wm, angle );
    }
}
