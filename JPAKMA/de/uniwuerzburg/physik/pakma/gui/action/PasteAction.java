package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;


public class PasteAction extends ActionStrategy {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {
            Widget w = ((ContextMenuItem)e.getSource()).getWidget();
            View v = w.getView();
            Command cmd = new PasteWidgetCommand( v, v.getDocument() );
            v.getCommandProcessor().execute( cmd );
        }

    }
}


