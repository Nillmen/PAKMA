package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;


public class EditPathWidgetAction extends ActionStrategy {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {
            Widget w = ((ContextMenuItem)e.getSource()).getWidget();
            WidgetPanel c = w.getPanel();
            c.removeSelection();
            WidgetModifier wm = new EditPathModifier( w );
            c.add( wm );
            ControlStrategy ctrl = wm.getControl();
            wm.addMouseListener( ctrl );
            wm.addMouseMotionListener( ctrl );
            c.setSelection( wm );
            c.repaint();
        }

    }
}






