package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 * Dieses Command streckt das Widget um sein Zentrum.
 * Funktioniert fuer alle Widgets.
 *
 * @version $Revision: 1.2 $
 * @see Command
 **/

public class ResizeWidgetCenterCommand extends Command {
    protected WidgetModel model;
    private double width;
    private double height;
    private boolean canDoIt = true;
    private Point2D center = null;

    public ResizeWidgetCenterCommand( WidgetModel model, int width, int height ) {
        this.model = model;
        this.width = width;
        this.height = height;
    }

    public ResizeWidgetCenterCommand( WidgetModel model, double width, double height ) {
        this.model = model;
        this.width = width;
        this.height = height;
    }
    
    public ResizeWidgetCenterCommand( WidgetModel model, Rectangle bounds ) {
        this.model = model;
        if ( bounds!=null ) {
        	this.width = bounds.getWidth();
        	this.height = bounds.getHeight();
        } else canDoIt = false;
    }

    protected void doIt() {
    	if ( model==null || !canDoIt ) return;
    	int x = model.getInt( WidgetModel.ATTR_X );
    	int y = model.getInt( WidgetModel.ATTR_Y );
    	double posx;
    	double posy;
    	if ( center==null ) {
    		int w = model.getInt( WidgetModel.ATTR_WIDTH );
    		int h = model.getInt( WidgetModel.ATTR_HEIGHT );
    		posx = x - ( width - w ) / 2;
    		posy = y - ( height - h ) / 2;
    	} else {
    		posx = center.getX() - width / 2;
    		posy = center.getY() - height / 2;
    		}
    	Widget proto = WidgetFactory.getPrototype( model );
    	if ( proto!=null ) {
    	    Command cmd;
            cmd = proto.getResizeCommand( model, width, height );
            if ( cmd!=null ) cmd.execute( null );
            cmd = proto.getMoveCommand( model, posx, posy );
            if ( cmd!=null ) cmd.execute( null );
        }
    }

    protected void undoIt() {
        doIt();
    }
    
    public void setCenter( Point2D center ) {
    	this.center = center;
    	}

    public String getDescription() {
        return "Resize widget around center";
    }
}


