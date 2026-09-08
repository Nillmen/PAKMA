package de.uniwuerzburg.physik.pakma.gui.command;


import java.awt.Rectangle;
import java.awt.geom.GeneralPath;
import java.awt.geom.Point2D;

import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 *
 * �ndert die Seitenl�ngen eines BorderWidgets unter
 * Beibehaltung des Mittelpunktes.
 *
 * Dieses Command geh�rt zu einer Gruppe alternativer
 * Commands f�r die Transformation von BorderWidgets.
 * 
 * Diese Commands sollen vorrangig in den Dialogen und zur
 * Laufzeit (also im PASCL-Skript) verwendet werden.
 *
 * Den Unterschied zu den zur Entwurfszeit verwendeten Commands
 * (ResizeTransformWidgetCommand, RotateTransformWidgetCommand, ...)
 * soll folgendes Beispiel erl�utern.
 *
 * Beispiel Resize (eines gedrehten Widgets):
 * Zur Entwurfszeit zieht man an den B�ppels und ver�ndert damit
 * die Gr��e des umgebenden Boundingrechtecks.
 * Im Dialog oder zur Laufzeit gibt man dagegen die tats�chlichen
 * Seitenl�ngen des gedrehten Objekts an.
 *
 * Die Bezeichnung des n-ten Punktes im Model ist p0n, angefangen bei
 * n=0.  Die erste Ziffer soll die Erweiterung auf Bezierkurven
 * erleichtern, bei denen eine Kurve durch drei Punkte charakterisert
 * ist, die dann z.B. p0n, p1n, p2n genannt werden koennen.
 *
 * @version $Revision: 1.7 $
 * @see Command, AffineTransform
 **/

public class AlternResizeTransformCommand extends TransformCoordinateCommandBase {
    private double width;
    private double height;

    public AlternResizeTransformCommand( WidgetModel model, double width, double height ) {
        super( model );
        this.width = width;
        this.height = height;
    }

    protected void doIt() {
    	if ( model==null ) return;
    	if ( !model.contains( TransformWidgetBase.NUMBER_OF_POINTS ) ) return;
    	if ( hasTrafo() ) {
    		Point2D dim = getTrafo().deltaTransformToScreen( width, height );
    		width = dim.getX();
    		height = dim.getY();
    		}
    	if ( width==0.0 ) width = 0.001;
    	if ( height==0.0 ) height = 0.001;
    	double x = model.getDouble( WidgetModel.ATTR_X );
    	double y = model.getDouble( WidgetModel.ATTR_Y );
    	double w = model.getDouble( WidgetModel.ATTR_WIDTH );
    	double h = model.getDouble( WidgetModel.ATTR_HEIGHT );
    	Point2D pO = model.getPoint( "p00" );
    	Point2D pA = model.getPoint( "p01" );
    	Point2D pB = model.getPoint( "p03" );
    	Point2D pZ = new Point2D.Double();
    	Point2D rot = model.getPoint( TransformWidgetBase.CENTER_OF_ROTATION );
    	//Drehzentrum relativ zu pO-pA, pO-pB:
    	double ax = pA.getX() - pO.getX();
    	double ay = pA.getY() - pO.getY();
    	double bx = pB.getX() - pO.getX();
    	double by = pB.getY() - pO.getY();
    	double det = ax * by - ay * bx;
    	if ( det==0.0 ) det = 0.01;
    	double m = ( by * rot.getX() - bx * rot.getY() - by * pO.getX() + bx * pO.getY() ) / det;
    	double n = - ( ay * rot.getX() - ax * rot.getY() - ay * pO.getX() + ax * pO.getY() ) / det;
    	//pA, pB neu berechnen (Streckung):
    	double dA = pA.distance( pO );
    	double dB = pB.distance( pO );
    	if ( dA!=0.0 ) dA = width / dA; else dA = 1.0;
    	if ( dB!=0.0 ) dB = height / dB; else dB = 1.0;
    	pA.setLocation( pO.getX() + ax * dA, pO.getY() + ay * dA );
    	pB.setLocation( pO.getX() + bx * dB, pO.getY() + by * dB );
    	//Verschieben, so dass alter auf neuem Mittelpunkt:
    	double mx = 0.5 * ( pA.getX() + pB.getX() );
    	double my = 0.5 * ( pA.getY() + pB.getY() );
    	double dx = mx - ( x + w / 2 );
    	double dy = my - ( y + h / 2 );
    	pO.setLocation( pO.getX() - dx, pO.getY() - dy );
    	pA.setLocation( pA.getX() - dx, pA.getY() - dy );
    	pB.setLocation( pB.getX() - dx, pB.getY() - dy );
    	pZ.setLocation( pA.getX() + pB.getX() - pO.getX(), pA.getY() + pB.getY() - pO.getY() );
    	//Drehzentrum absolut:
    	ax = pA.getX() - pO.getX();
    	ay = pA.getY() - pO.getY();
    	bx = pB.getX() - pO.getX();
    	by = pB.getY() - pO.getY();
    	rot.setLocation( m * ax + n * bx + pO.getX(), m * ay + n * by + pO.getY() );
    	//Neue Bounds:
    	GeneralPath path = new GeneralPath();
    	path.moveTo( (float) pO.getX(), (float) pO.getY() );
    	path.lineTo( (float) pA.getX(), (float) pA.getY() );
    	path.lineTo( (float) pZ.getX(), (float) pZ.getY() );
    	path.lineTo( (float) pB.getX(), (float) pB.getY() );
    	Rectangle r = path.getBounds();
    	//Ab ins model:
    	model.beginTransaction();
    	model.setPoint( "p00", pO );
    	model.setPoint( "p01", pA );
    	model.setPoint( "p02", pZ );
    	model.setPoint( "p03", pB );
    	model.setPoint( TransformWidgetBase.CENTER_OF_ROTATION, rot );
    	model.setDouble( WidgetModel.ATTR_X, r.x );
    	model.setDouble( WidgetModel.ATTR_Y, r.y );
    	model.setDouble( WidgetModel.ATTR_WIDTH, r.width );
    	model.setDouble( WidgetModel.ATTR_HEIGHT, r.height );
    	model.endTransaction();
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "Resize widget";
    }
}
