package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;


/**
 * ResizePolygonControl
 *
 * @version $Revision: 1.9 $
 **/

public class ResizePolygonControl extends ResizeWidgetControl {
    protected Command getResizeCmd( WidgetModifier mod, Rectangle rect ) {
    	return new ResizeTransformWidgetCommand( mod.getModel(), rect );
    }

    protected Command getMoveCmd( WidgetModifier mod, Rectangle rect ) {
        return new ResizeTransformWidgetCommand( mod.getModel(), rect );
    }
}
