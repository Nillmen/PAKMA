package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.model.WidgetModel;


public class RemoveImageAction extends FileAction {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {
            Widget w = ((ContextMenuItem)e.getSource()).getWidget();
            WidgetModel m = w.getModel();
            View v = w.getView();
            v.execute( new ImageWidgetCommand( m, null ) );
        }
    }
}
