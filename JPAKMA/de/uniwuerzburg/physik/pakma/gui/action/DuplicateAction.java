package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.*;
import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;

public class DuplicateAction extends ActionStrategy {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {
            Widget w = ((ContextMenuItem)e.getSource()).getWidget();
            WidgetModel wm = w.getModel();
            View v = w.getView();
            Point p = w.getLocation();
            p = new Point( (int)p.getX(), (int)p.getY() );
            p.translate( 10, 10 );
            Command cmd = new CreateWidgetCommand( p,
                                                   v.getDocument(),
                                                   w,
                                                   wm.getPanelID() );
            v.getCommandProcessor().execute( cmd );
        }
    }
}
