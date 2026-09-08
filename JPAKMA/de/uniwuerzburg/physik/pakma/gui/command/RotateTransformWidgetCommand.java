package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 * RotateTransformWidgetCommand
 *
 * Transformiert ein Polygon.
 *
 * So �hnlich k�nnte auch ein ShearTransformWidgetCommand
 * aussehen.
 *
 * Die Drehung des Polygons wird durch den Drehwinkel
 * <code>phi</code> beschrieben.
 * <code>phi</code> ist ein absoluter Drehwinkel.
 * Der Drehpunkt ist Fixpunkt.
 *
 * Die Bezeichnung des n-ten Punktes im Model ist p0n, angefangen bei
 * n=0.  Die erste Ziffer soll die Erweiterung auf Bezierkurven
 * erleichtern, bei denen eine Kurve durch drei Punkte charakterisert
 * ist, die dann z.B. p0n, p1n, p2n genannt werden koennen.
 *
 * @version $Revision: 1.9 $
 * @see Command, AffineTransform
 **/

public class RotateTransformWidgetCommand extends Command {
    private WidgetModel model;
    private Double phi;

    public RotateTransformWidgetCommand( WidgetModel model, Double phi ) {
        this.model = model;
        this.phi = phi;
    }

    protected void doIt() {
    	Double oldPhi = new Double( model.getDouble( WidgetModel.ATTR_ANGLE ) );
    	if ( model!=null && phi !=null ) {
    		double dphi = phi.doubleValue() - oldPhi.doubleValue();
    		//1. Lesen des Path (incl. Drehpunkt am Ende) aus dem model.
    		//2. Transformieren der entsprechenden Shape.
    		//3. Schreiben der Shape ins model.
    		//4. Schreiben der Bounds ins model.
    		//1:
    		Point2D pt;
    		GeneralPath path = new GeneralPath();
    		int n = model.getInt( TransformWidgetBase.NUMBER_OF_POINTS );
    		pt = model.getPoint( "p00" );
    		path.moveTo( (float) pt.getX(), (float) pt.getY() );
    		for (int i=1; i<n; i++) {
            		pt = model.getPoint( "p0"+i );
            		path.lineTo( (float) pt.getX(), (float) pt.getY() );
        	}
    		//2:
    		Shape shape = path;
    		Point2D rp = model.getPoint( TransformWidgetBase.CENTER_OF_ROTATION );
    		AffineTransform at = new AffineTransform();
    		at.setToRotation( - dphi, rp.getX(), rp.getY() );
    		shape = at.createTransformedShape( shape );
    		//3:
    		PathIterator pathIt = shape.getPathIterator(null);
    		float[] coords = new float[6];
    		model.beginTransaction();
    		for (int i=0; i<n; i++) {
            		pathIt.currentSegment(coords);
            		model.setPoint( "p0"+i, new Point2D.Double( (double) coords[0], (double) coords[1] ) );
            		pathIt.next();
        	}
        	//4:
    		//Die folgenden Eintragungen enthalten die Abmessungen des
        	//Boundingrechtecks und sollten als NUR-LESEN-Eigenschaften
        	//verstanden werden.
    		Rectangle r = shape.getBounds();
    		model.setInt( WidgetModel.ATTR_X, r.x );
        	model.setInt( WidgetModel.ATTR_Y, r.y );
        	model.setInt( WidgetModel.ATTR_WIDTH, r.width );
        	model.setInt( WidgetModel.ATTR_HEIGHT, r.height );
        	//Drehwinkel (absolut):
        	model.setDouble( WidgetModel.ATTR_ANGLE, phi.doubleValue() % ( 2 * Math.PI ) );
    		model.endTransaction();
    		}
    	phi = oldPhi;
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "Rotate widget";
    }
}
