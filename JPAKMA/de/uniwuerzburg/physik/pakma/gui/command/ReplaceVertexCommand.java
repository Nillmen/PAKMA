package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;
import java.awt.geom.Point2D;


/**
 *
 * Diese Klasse ersetzt einen Punkt in einem Polygon
 *
 * <code>position</code> bezeichnet die Position des Punktes im
 * Polygon, der ersetzt werden soll (angefangen bei 0).
 *
 * Ist <code>position</code> gr��er als die Position des letzten
 * Punktes im Polygon oder negativ, dann wird der letzte Punkt
 * ersetzt.
 *
 * ReplaceVertexCommand wird von EditPolygonControl benutzt.
 *
 * Die Bezeichnung des n-ten Punktes im Model ist p0n, angefangen bei
 * n=0.  Die erste Ziffer soll die Erweiterung auf Bezierkurven
 * erleichtern, bei denen eine Kurve durch drei Punkte charakterisert
 * ist, die dann z.B. p0n, p1n, p2n genannt werden koennen.
 *
 * @version $Revision: 1.11 $
 * @see Command
 **/

public class ReplaceVertexCommand extends Command {
    private WidgetModel model;
    private Point2D newPoint = new Point2D.Double();
    private int position;

    public ReplaceVertexCommand( WidgetModel model,
                                 Point2D newPoint, int position ) {
        this.model = model;
	this.newPoint.setLocation( newPoint );
	this.position = position;
    }

    protected void doIt() {
    	if (newPoint != null) {
            int numPoints = 0;
            if (model.contains( TransformWidgetBase.NUMBER_OF_POINTS )) {
                numPoints = model.getInt( TransformWidgetBase.NUMBER_OF_POINTS );
            }
            if (numPoints > 0) {
                if ( (position<0) || (position>=numPoints)) {
                    position = numPoints - 1;
                }
                model.beginTransaction();
                model.setInt( WidgetModel.ATTR_X, 0 );
                model.setInt( WidgetModel.ATTR_Y, 0 );
                model.setPoint("p0"+position, newPoint);
                
                //Boundingrechteck:
                Point2D pt = model.getPoint( "p00" );
                Rectangle rect = new Rectangle( (int) pt.getX(), (int) pt.getY(), 0 , 0 );
                for ( int i=1; i<numPoints; i++ ) {
            	    pt = model.getPoint( "p0"+i );
            	    rect.add( (int) pt.getX(), (int) pt.getY() );
        	    }
                //Die folgenden Eintragungen enthalten die Abmessungen des
                //Boundingrechtecks und sollten als NUR-LESEN-Eigenschaften
                //verstanden werden:
    	        model.setInt( WidgetModel.ATTR_X, rect.x );
                model.setInt( WidgetModel.ATTR_Y, rect.y );
                model.setInt( WidgetModel.ATTR_WIDTH, rect.width );
                model.setInt( WidgetModel.ATTR_HEIGHT, rect.height );
                
                model.endTransaction();
            }
        }
    }

    protected void undoIt() {
        //*hier muss der letzte Punkt aus dem model gel�scht werden
        doIt();
    }

    public String getDescription() {
        return "replace vertex in PolygonWidget";
    }
}

