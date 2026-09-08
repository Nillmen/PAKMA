package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;
import java.awt.geom.Point2D;


/**
 * ShearBorderCommand
 *
 * �ndert einen Punkt und passt den gegen�berliegenden so an,
 * dass das Parallelogramm erhalten bleibt, wobei die anderen
 * beiden Punkte konstant bleiben.
 * Daraus ergibt sich so etwas wie eine Scherung/Spiegelung.
 *
 * BUG:
 * Wenn am rechten B�ppel gezogen wird (isLeftHand==false), dann
 * ruckelt das Objekt ziemlich. Grund sind Rundungsfehler, aber
 * NICHT HIER bei der Berechnung der Eckpunkte, sondern beim
 * Zeichnen des Objekts in den entsprechend transformierten
 * Graphikkontext.
 *
 * zuletzt bearbeitet von M. Suleder 22.06.2001
 * @version $Revision: 1.3 $
 **/

public class ShearBorderCommand extends Command {
    private WidgetModel model;
    private Point2D corner;
    private boolean isLeftHand;


    public ShearBorderCommand( WidgetModel model, Point2D corner, boolean isLeftHand ) {	
        this.model = model;
	this.corner = corner;
	this.isLeftHand = isLeftHand;
    }

    protected void doIt() {
    	if ( (corner != null) ) {
    	    Point2D pointO, pointA, pointB, pointZ;
    	    boolean firstEntry = !model.contains( TransformWidgetBase.NUMBER_OF_POINTS );
    	    if ( firstEntry ) {
    	    	//Wenn die Eckpunkte noch nicht im model stehen, muessen
    		//Sie aus den bounds berechnet werden:
    		int x = model.getInt( WidgetModel.ATTR_X );
       	        int y = model.getInt( WidgetModel.ATTR_Y );
    	        int w = model.getInt( WidgetModel.ATTR_WIDTH );
    	        int h = model.getInt( WidgetModel.ATTR_HEIGHT );
    		pointO = new Point( x, y );
    		pointA = new Point( x + w, y );
    		pointB = new Point( x, y + h );
    		pointZ = new Point( x + w, y + h );
    	    } else {
    		pointO = model.getPoint( BorderWidget.POINT_O );
    	    	pointA = model.getPoint( BorderWidget.POINT_A );
    	    	pointB = model.getPoint( BorderWidget.POINT_B );
    	    	pointZ = model.getPoint( BorderWidget.POINT_Z );
    		}
    	    double ox, oy;
    	    if ( isLeftHand ) {
    	    	ox = corner.getX() + pointA.getX() + pointB.getX() - 2 * pointO.getX();
    	    	oy = corner.getY() + pointA.getY() + pointB.getY() - 2 * pointO.getY();
    	    	pointZ.setLocation( ox, oy );
    	    	pointO.setLocation( corner );
    	    } else {
    		ox = corner.getX() + pointO.getX() + pointZ.getX() - 2 * pointA.getX();
    	    	oy = corner.getY() + pointO.getY() + pointZ.getY() - 2 * pointA.getY();
    	    	pointB.setLocation( ox, oy );
    	    	pointA.setLocation( corner );
    		}
    	    //Boundingrechteck:
            Rectangle r = new Rectangle( (int) pointO.getX(), (int) pointO.getY(), 0 , 0 );
            r.add( (int) pointA.getX(), (int) pointA.getY() );
            r.add( (int) pointB.getX(), (int) pointB.getY() );
            r.add( (int) pointZ.getX(), (int) pointZ.getY() );
            model.beginTransaction();
            if ( firstEntry ) {
            	int x = model.getInt( WidgetModel.ATTR_X );
    	        int y = model.getInt( WidgetModel.ATTR_Y );
    	        int w = model.getInt( WidgetModel.ATTR_WIDTH );
    	        int h = model.getInt( WidgetModel.ATTR_HEIGHT );
            	model.setInt( TransformWidgetBase.NUMBER_OF_POINTS, 4 );
            	model.setPoint( TransformWidgetBase.CENTER_OF_ROTATION, new Point2D.Double( x + w / 2, y + h / 2 ) );
        	}
            model.setPoint( BorderWidget.POINT_A , pointA );
            model.setPoint( BorderWidget.POINT_B , pointB );
            model.setPoint( BorderWidget.POINT_O , pointO );
            model.setPoint( BorderWidget.POINT_Z , pointZ );
            //Die folgenden Eintragungen enthalten die Abmessungen des
            //Boundingrechtecks und sollten als NUR-LESEN-Eigenschaften
            //verstanden werden:
    	    model.setInt( WidgetModel.ATTR_X, r.x );
            model.setInt( WidgetModel.ATTR_Y, r.y );
            model.setInt( WidgetModel.ATTR_WIDTH, r.width );
            model.setInt( WidgetModel.ATTR_HEIGHT, r.height );
            model.endTransaction();
        }
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "change a point and its opponent in BorderWidget";
    }
}


