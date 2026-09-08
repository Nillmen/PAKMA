package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;


public class DeleteAllWidgetsAction extends ActionStrategy {
    private WidgetPanel panel;

    public DeleteAllWidgetsAction( WidgetPanel panel ) {
        this.panel = panel;
    }

    public void actionPerformed( ActionEvent e ) {
        if ( panel!=null ) {
            View v = panel.getView();
            v.execute( new ClearWidgetsCommand( panel.getDocument(),
                                                panel.getPanelID() ) );
        }
    }
}
