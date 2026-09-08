package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.*;
import java.awt.event.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;

/**
 * ResizeWidgetStrategy
 *
 * @version $Revision: 1.3 $
 **/

public class ResizeWidgetCenterControl extends ResizeWidgetControl {
    private Point2D center = null;

    protected Command getResizeCmd( WidgetModifier mod, Rectangle rect ) {
    	ResizeWidgetCenterCommand cmd = new ResizeWidgetCenterCommand( mod.getModel(), rect );
    	cmd.setCenter( center );
        return cmd;
    }

    public void mousePressed( MouseEvent e ) {
        super.mousePressed( e );
        if ( e.getSource() instanceof WidgetModifier ) {
        	WidgetModifier wm = (WidgetModifier) e.getSource();
        	int x = wm.getModel().getInt( WidgetModel.ATTR_X );
        	int y = wm.getModel().getInt( WidgetModel.ATTR_Y );
        	int w = wm.getModel().getInt( WidgetModel.ATTR_WIDTH );
        	int h = wm.getModel().getInt( WidgetModel.ATTR_HEIGHT );
        	center = new Point2D.Double( x + w / 2, y + h / 2 );
        }
    }
}
