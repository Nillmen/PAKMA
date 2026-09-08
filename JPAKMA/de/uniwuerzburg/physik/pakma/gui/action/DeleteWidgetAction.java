package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;


public class DeleteWidgetAction extends ActionStrategy {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {            
            Widget w = ((ContextMenuItem)e.getSource()).getWidget();
            Command cmd = new DeleteWidgetCommand( w.getModel() );
            w.getView().execute( cmd );
        }
    }
}
