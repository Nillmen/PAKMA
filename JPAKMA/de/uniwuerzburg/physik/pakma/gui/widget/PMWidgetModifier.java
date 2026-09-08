package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.util.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;

/**
 *
 * @see Widget
 * @version $Revision: 1.4 $
 **/

public class PMWidgetModifier extends ResizeModifier {
    
    public PMWidgetModifier( Widget widget ) {
        this( widget, Color.blue );
    }

    public PMWidgetModifier( Widget widget, Color c ) {
        super( widget, c );
    }

    public int getHotSpot( int x, int y ) {
        return SPOT_NONE;
    }

    public ControlStrategy getControl() {
        return new MovePMWidgetControl();
    }

    protected void update( Observable o ) {
        super.update( o );
        if ( widget!=null ) {
            String toolTip = widget.getToolTipText();
            if ( toolTip!=getToolTipText() )
                setToolTipText( toolTip );
        }
    }
}
