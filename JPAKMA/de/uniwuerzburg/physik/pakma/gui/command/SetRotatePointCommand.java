package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 *
 * SetRotatePointCommand
 *
 * @version $Revision: 1.5 $
 * @see Command
 **/

public class SetRotatePointCommand extends Command {
    private WidgetModel model;
    private Point2D rot;

    public SetRotatePointCommand( WidgetModel model, Point2D rot ) {
        this.model = model;
        this.rot = rot;
    }

    protected void doIt() {
    	double x = model.getPoint( TransformWidgetBase.CENTER_OF_ROTATION ).getX();
    	double y = model.getPoint( TransformWidgetBase.CENTER_OF_ROTATION ).getY();
    	Point2D oldRot = new Point2D.Double( x, y );
        if ( model!=null && rot!=null ) {
        	model.beginTransaction();
		model.setPoint( TransformWidgetBase.CENTER_OF_ROTATION, rot );
    		model.endTransaction();
    		}
    	rot = oldRot;
    	}

    
    protected void undoIt() {
        doIt();
    }

    
    public String getDescription() {
        return "set center of rotation";
    }



}


