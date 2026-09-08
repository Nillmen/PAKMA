package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;

public class WidgetControlCenterAction extends ActionStrategy {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ToolBarButton ) {
            ToolBarButton b = (ToolBarButton)e.getSource();
            View v = b.getView().getCurrentView();
            WidgetControlFrame wcc = (WidgetControlFrame)v.getAttribute( "wcc" );
            if ( wcc==null ) {
                //WidgetPanel p = (WidgetPanel)v.getAttribute( View.VIEW_ATTR_CANVAS );
                if ( v!=null ) {
                    wcc = new WidgetControlFrame( v );
                    v.setAttribute( "wcc", wcc );
                }
            }
            if ( wcc!=null )
                wcc.show();
        }
    }
}

