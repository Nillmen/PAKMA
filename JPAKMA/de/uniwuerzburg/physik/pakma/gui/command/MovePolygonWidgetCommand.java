package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 * Verschiebt den Mittelpunkt eines PolygonWidgets
 * nach posx, posy.
 *
 * Dieses Command soll vorrangig in den Dialogen und zur
 * Laufzeit (also im PASCL-Skript) verwendet werden.
 *
 * Funktioniert auch f�r TransformWidgetBase.
 *
 * @see Command
 **/

public class MovePolygonWidgetCommand extends TransformCoordinateCommandBase {
    private double posx;
    private double posy;

    public MovePolygonWidgetCommand( WidgetModel model, int posx, int posy ) {
        super( model );
	this.posx = posx;
	this.posy = posy;        
    }

    public MovePolygonWidgetCommand( WidgetModel model, double posx, double posy ) {
        super( model );
	this.posx = posx;
	this.posy = posy;        
    }
    
    protected void doIt() {
    	if ( hasTrafo() ) {
    		Point2D pos = getTrafo().transformToScreen( posx, posy );
    		posx = pos.getX();
    		posy = pos.getY();
    		}
	double w = model.getDouble( WidgetModel.ATTR_WIDTH );
	double h = model.getDouble( WidgetModel.ATTR_HEIGHT );
	Command cmd = new ResizeTransformWidgetCommand( model,
		new Point2D.Double( posx, posy ),
		new Point2D.Double( w, h ) );
	cmd.execute( null );
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "Move widget";
    }
}
