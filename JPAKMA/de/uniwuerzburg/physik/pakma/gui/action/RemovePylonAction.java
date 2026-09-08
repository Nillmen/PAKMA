package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.model.WidgetModel;


public class RemovePylonAction extends ActionStrategy {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {
            ContextMenuItem mi = (ContextMenuItem)e.getSource();
            Widget w = mi.getWidget();

            if ( w instanceof PylonWidget ) {
                PylonWidget pw = (PylonWidget)w;
                String via = pw.getKey();
                WidgetModel m = w.getModel();
                View v = w.getView();
                v.execute( new RemovePylonCommand( m, via ) );
            }
        }
    }
}




