package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;

public class HelpAction extends ActionStrategy {
    private final static String ATTR = "helpViewer";

    public void actionPerformed( ActionEvent e ) {
        HelpViewer helpViewer = (HelpViewer)Application.getAttribute( ATTR );
        if ( helpViewer==null ) {
            helpViewer = new HelpViewer();
            Application.setAttribute( ATTR, helpViewer );
        }
        helpViewer.show();
    }
}

