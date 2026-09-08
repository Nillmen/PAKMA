package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.util.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;


/**
 *
 * @see Widget
 * @version $Revision: 1.5 $
 **/

public class ResizePolygonModifier extends ResizeModifier {
    
    public ResizePolygonModifier( Widget widget ) {
        this( widget, Color.black );
    }

    public ResizePolygonModifier( Widget widget, Color c ) {
        super( widget, c );
    }

    public ControlStrategy getControl() {
        return new ResizePolygonControl();
    }

    protected void update( Observable o ) {
    	if ( widget instanceof TransformWidgetBase ) {
            Rectangle r = ((TransformWidgetBase)widget).getPath().getBounds();
            setBounds( (int) r.getX() - X_OFFSET,
                       (int) r.getY() - Y_OFFSET,
                       (int) r.getWidth() + HANDLE_WIDTH,
                       (int) r.getHeight() + HANDLE_HEIGHT );
        }
    }
}
