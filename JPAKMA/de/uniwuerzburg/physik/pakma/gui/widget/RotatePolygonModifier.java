package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;


/**
 *
 * @see Widget
 * @version $Revision: 1.5 $
 **/

public class RotatePolygonModifier extends RotateModifier {
    
    public RotatePolygonModifier( Widget widget ) {
        super( widget );
    }

    public RotatePolygonModifier( Widget widget, int radius ) {
        super( widget, radius );
    }

    public RotatePolygonModifier( Widget widget, int radius, Color c ) {
        super( widget, radius, c );
    }

    public ControlStrategy getControl() {
        return new RotatePolygonControl();
    }
}
