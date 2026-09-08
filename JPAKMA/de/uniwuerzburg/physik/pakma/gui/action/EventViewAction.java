package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;

public class EventViewAction extends ActionStrategy {
    private final static String ATTR = "eventViewer";

    public void actionPerformed( ActionEvent e ) {
        EventLogViewer elv = (EventLogViewer)Application.getAttribute( ATTR );
        if ( elv==null ) {
            elv = new EventLogViewer();
            Application.setAttribute( ATTR, elv );
        }
        elv.show();
    }
}

