package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


public class GridAction extends ActionStrategy {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ToolBarButton ) {
            ToolBarButton b = (ToolBarButton)e.getSource();
            View v = b.getView();
            WidgetPanel c = (WidgetPanel)v.getAttribute( View.VIEW_ATTR_CANVAS );
            PlacementManager pm = c.getPlacement();
            if ( b.isSelected() )
                pm = new GridPlacement( 16 );
            else
                pm = new FreePlacement();
            c.setPlacement( pm );
        }
    }
}

