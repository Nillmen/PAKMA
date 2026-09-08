package de.uniwuerzburg.physik.pakma.gui.command;

import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;
import java.awt.geom.Point2D;
import java.awt.*;


/**
 *
 * Diese Klasse f�gt einem Polygon einen neuen Punkt hinzu.
 *
 * <code>position</code> bezeichnet die Position hinter der
 * der neue Punkt eingef�gt wird (angefangen bei 0).
 *
 * InsertVertexCommand wird von EditPolygonControl benutzt.
 *
 * Die Bezeichnung des n-ten Punktes im Model ist p0n, angefangen bei n=0.
 * Die erste Ziffer soll die Erweiterung auf Bezierkurven erleichtern,
 * bei denen eine Kurve durch drei Punkte charakterisert ist,
 * die dann z.B. p0n, p1n, p2n genannt werden koennen.
 *
 * @version $Revision: 1.8 $
 * @see Command
 **/

public class InsertVertexCommand extends Command {
    private WidgetModel model;
    private Point newPoint;
    private int position;
    
    public InsertVertexCommand( WidgetModel model,
                                Point newPoint, int position ) {
        this.model = model;
	this.newPoint = new Point(newPoint);
	this.position = position;
    }

    protected void doIt() {
    	int numPoints = 0;
    	if (model.contains( TransformWidgetBase.NUMBER_OF_POINTS )) {
            numPoints = model.getInt( TransformWidgetBase.NUMBER_OF_POINTS );
        }

    	if ( (numPoints > 0) && !(position < 0) && (position < numPoints) ) {
            model.beginTransaction();
            //Punkteindex nach oben verschieben:
            Point2D act = new Point2D.Double();
            for ( int i=numPoints+1; i>position; i--) {
                act = model.getPoint( "p0"+(i-1) );
                model.setPoint("p0"+i, act);
            }
            //Neuen Punkt einf�gen:
            model.setPoint("p0"+(position+1), newPoint);
            model.setInt(TransformWidgetBase.NUMBER_OF_POINTS, numPoints + 1);
            model.endTransaction();
        }
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "insert vertex in PolygonWidget";
    }
}


