package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;


public class EditWidgetLabelAction extends ActionStrategy {
    private int position;

    public EditWidgetLabelAction( int position ) {
        this.position = position;
    }

    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {
            Widget w = ((ContextMenuItem)e.getSource()).getWidget();
            if ( w instanceof LabeledWidget ) {
                String l = JOptionPane.showInputDialog( 
                              LT( "Please enter a label text" ) );
                
                View v = w.getView();
                Command cmd = new SetWidgetLabelCommand( w.getModel(),
                                                         l, position );
                v.getCommandProcessor().execute( cmd );
            }
        }
    }
}



