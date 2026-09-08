package de.uniwuerzburg.physik.pakma.gui.command;

import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;
import java.awt.geom.Point2D;


/**
 * ArrowWidgetCommand
 *
 * Schreibt Anfangs-, Endpunkt von ArrowWidget ins Model.
 *
 * Soll ein Punkt unver�ndert bleiben, kann <code>null</code>
 * �bergeben werden.
 *
 * Wenn <code>isPolarUsed=true</code> ist, wird im Argument
 * <code>to</code> eine Angabe von Laenge und Winkel erwartet
 * (Polarkoordinaten mit Nullpunkt im Punkt <code>from</code>).
 *
 * zuletzt bearbeitet von M. Suleder 21.02.2001
 * @version $Revision: 1.8 $
 * @see Command, ParamSpringCommand
 **/

public class ArrowWidgetCommand extends TransformCoordinateCommandBase {
    private Point2D from;
    private Point2D to;
    private boolean isPolarUsed = false;
    private boolean newFrom = true;
    private boolean newTo = true;

    public ArrowWidgetCommand( WidgetModel model, Point2D from, Point2D to ) {	
    	super( model );
	this.from = from;
	this.to   = to;
    }
    
    public ArrowWidgetCommand( WidgetModel model, Point2D from, Point2D to, boolean isPolarUsed ) {	
    	super( model );
	this.from = from;
	this.to = to;
	this.isPolarUsed = isPolarUsed;
    }
    
    protected void doIt() {
        Point2D oldFrom = new Point2D.Double();
        oldFrom.setLocation( model.getPoint( ArrowWidget.NAME_OF_STARTPOINT ) );
        Point2D oldTo = new Point2D.Double();
        oldTo.setLocation( model.getPoint( ArrowWidget.NAME_OF_ENDPOINT ) );
        if ( from==null ) {
        	newFrom = false;
        	from = new Point2D.Double();
        	from.setLocation( oldFrom );
        }
        if ( to==null ) {
        	newTo = false;
        	to = new Point2D.Double();
        	to.setLocation( oldTo );
       	} 
	if ( isPolarUsed ) {
		if ( hasTrafo() ) {
			if ( newFrom ) from = getTrafo().transformToScreen( from );
			if ( newTo ) to = getTrafo().p2cTransformToScreen( to );
		} else {
			to = CoordinateTransform.polarToCartesian( to );
			}
		to.setLocation( from.getX() + to.getX(), from.getY() + to.getY() );
	} else {
		if ( hasTrafo() ) {
			if ( newFrom ) from = getTrafo().transformToScreen( from );
			if ( newTo ) to = getTrafo().transformToScreen( to );
		}
	}
        model.beginTransaction();
        model.setPoint( ArrowWidget.NAME_OF_STARTPOINT, from );
        model.setPoint( ArrowWidget.NAME_OF_ENDPOINT, to );
        model.endTransaction();
        from = oldFrom;
        to = oldTo;
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "edit start/end-point in ArrowWidget";
    }
    
    public void setPolarUsed( boolean b ) {
    	isPolarUsed = b;
	}

    public boolean isPolarUsed() {
    	return isPolarUsed;
    	}
    
}


