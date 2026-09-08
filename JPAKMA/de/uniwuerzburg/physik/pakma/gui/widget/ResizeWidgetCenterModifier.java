package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;


/**
 *
 * @see Widget
 * @version $Revision: 1.2 $
 **/

public class ResizeWidgetCenterModifier extends ResizeModifier {
    
    public ResizeWidgetCenterModifier( Widget widget ) {
        this( widget, Color.black );
    }

    public ResizeWidgetCenterModifier( Widget widget, Color c ) {
        super( widget, c );
        setBounds( getX()-X_OFFSET, getY()-Y_OFFSET,
                   getWidth()+HANDLE_WIDTH, getHeight()+HANDLE_HEIGHT );
    }


    public ControlStrategy getControl() {
        return new ResizeWidgetCenterControl();
    }


}
