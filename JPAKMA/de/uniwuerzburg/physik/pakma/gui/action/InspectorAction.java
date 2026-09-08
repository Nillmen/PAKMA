package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.model.*;

public class InspectorAction extends ActionStrategy {
    private final static String ATTR = "widgetInspector";

    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ToolBarButton ) {
            ToolBarButton b = (ToolBarButton)e.getSource();
            View v = b.getView();
            Document doc = v.getDocument();

            InspectorFrame i = (InspectorFrame)Application.getAttribute( ATTR );
            if ( i==null ) {
                i = new InspectorFrame( doc );
                Application.setAttribute( ATTR, i );
            }
            i.setDocument( doc );
            i.show();
        }
    }
}

