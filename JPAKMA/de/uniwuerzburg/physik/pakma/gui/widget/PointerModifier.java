//
//  PointerModifier.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Tue Nov 26 2002.
//  Copyright (c) 2002 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;


public class PointerModifier extends WidgetModifier {
    public PointerModifier( Widget widget ) {
        super( widget, Color.black );
    }

    public void paintComponent( Graphics g ) {
        super.paintComponent( g );
    }

    public ControlStrategy getControl() {
        return new WidgetDesignControl();
    }

    protected void update( Observable o ) {
        WidgetModel model = widget.getModel();
        setBounds( model.getInt( WidgetModel.ATTR_X ),
                   model.getInt( WidgetModel.ATTR_Y ),
                   model.getInt( WidgetModel.ATTR_WIDTH ),
                   model.getInt( WidgetModel.ATTR_HEIGHT ) );
    }
}
