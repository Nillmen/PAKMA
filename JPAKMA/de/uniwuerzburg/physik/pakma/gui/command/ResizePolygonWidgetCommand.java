package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 * Ändert die Größe eines PolygonWidgets unter
 * Beibehaltung des Mittelpunkts.
 *
 * Dieses Command soll vorrangig in den Dialogen und zur
 * Laufzeit (also im PASCL-Skript) verwendet werden.
 *
 * Funktioniert auch für TransformWidgetBase.
 *
 * @see Command
 **/

public class ResizePolygonWidgetCommand extends TransformCoordinateCommandBase {
    private double width;
    private double height;

    public ResizePolygonWidgetCommand( WidgetModel model, int width, int height ) {
        this( model, (double)width, (double)height );
    }

    public ResizePolygonWidgetCommand( WidgetModel model, double width, double height ) {
        super( model );
	this.width = width;
	this.height = height;        
    }
    
    protected void doIt() {
        if ( hasTrafo() ) {
            Point2D dim = getTrafo().deltaTransformToScreen( width, height );
            width = dim.getX();
            height = dim.getY();
        }
	double x = model.getDouble( WidgetModel.ATTR_X );
	double y = model.getDouble( WidgetModel.ATTR_Y );
	double w = model.getDouble( WidgetModel.ATTR_WIDTH );
	double h = model.getDouble( WidgetModel.ATTR_HEIGHT );
	double dx = (width - w) / 2;
	double dy = (height - h) / 2;
        Command cmd = new ResizeTransformWidgetCommand( model,
                                                        new Point2D.Double( x - dx, y - dy ),
                                                        new Point2D.Double( width, height ) );
        cmd.execute( null );
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "Resize widget";
    }
}
