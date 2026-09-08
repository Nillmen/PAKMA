package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 *
 * Schert im BorderWidget die H�henkante gegen die
 * untere Breitenkante um den Winkel beta.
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
 * @version $Revision: 1.4 $
 * @see Command
 **/

public class AlternShearTransformCommand extends Command {
    private WidgetModel model;
    private double beta;

    public AlternShearTransformCommand( WidgetModel model, double beta ) {
        this.model = model;
        this.beta = beta;
    }

    protected void doIt() {
    	if ( model==null ) return;
    	if ( !model.contains( TransformWidgetBase.NUMBER_OF_POINTS ) ) return;
    	beta = beta % ( Math.PI / 2 );
    	double abeta = model.getDouble( TransformWidgetBase.ATTR_SHEAR_ANGLE );
    	Point2D pO = model.getPoint( "p00" );
    	Point2D pA = model.getPoint( "p01" );
    	Point2D pB = model.getPoint( "p03" );
    	Point2D pZ = model.getPoint( "p02" );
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
    	//pO neu berechnen (Scherung):
    	double d = pO.distance( pB );
    	double nbx = pO.getX() - pB.getX();
    	double nby = pO.getY() - pB.getY();
    	AffineTransform at = AffineTransform.getRotateInstance( beta - abeta );
    	Point2D pBO = new Point2D.Double( -bx, -by );
    	at.deltaTransform( pBO, pBO );
    	double f = Math.cos( abeta ) / Math.cos( beta );
    	pBO.setLocation( pBO.getX() * f , pBO.getY() * f );
    	pO.setLocation( pB.getX() + pBO.getX(), pB.getY() + pBO.getY() );
    	pA.setLocation( pO.getX() + pZ.getX() - pB.getX(), pO.getY() + pZ.getY() - pB.getY() );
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
    	model.setInt( WidgetModel.ATTR_X, r.x-1 );
    	model.setInt( WidgetModel.ATTR_Y, r.y-1 );
    	model.setInt( WidgetModel.ATTR_WIDTH, r.width );
    	model.setInt( WidgetModel.ATTR_HEIGHT, r.height );
    	model.setDouble( TransformWidgetBase.ATTR_SHEAR_ANGLE, beta );
    	model.endTransaction();
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "Shear widget";
    }
}
