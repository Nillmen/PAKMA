package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;


public class EditTextWidgetAction extends ActionStrategy {
    private int position;


    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {
            Widget w = ((ContextMenuItem)e.getSource()).getWidget();
            if ( w instanceof TextWidget ) {
                String salt = ( (TextWidget)w ).getText();
                String sneu = JOptionPane.showInputDialog( LT( "Please enter a text" ) );
                Command cmd = new EditTextWidgetCommand( w.getModel(), sneu );
                cmd.execute( null );
            }
        }
    }
}



