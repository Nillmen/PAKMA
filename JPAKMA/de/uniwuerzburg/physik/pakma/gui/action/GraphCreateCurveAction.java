package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;


public class GraphCreateCurveAction extends ActionStrategy {
    
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {
            Widget w = ( (ContextMenuItem) e.getSource() ).getWidget();
            String s = JOptionPane.showInputDialog( "Please enter the numberof the scale, the curve shall belong to" );
            int i = 0;
            try {
            	i = ( new Integer( s ) ).intValue();
            	}
            catch (NumberFormatException nfe) {
            	System.err.println( nfe );
            	return;
            	}
            Command cmd = new GraphCreateCurveCommand( w.getModel(), i );
            cmd.execute( null ); 
        }
    }


}

