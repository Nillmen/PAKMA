package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;

public class ClearCanvasAction extends ActionStrategy {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ToolBarButton ) {
            ToolBarButton b = (ToolBarButton)e.getSource();
            View v = b.getView();
            try {
                WidgetPanel wp = (WidgetPanel)v.getAttribute( View.VIEW_ATTR_CANVAS );
                wp.clearStampCanvas();
            } catch ( Exception ex ) {
            }
        }
    }
}

