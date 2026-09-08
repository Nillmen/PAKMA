package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;


public class RotateWidgetAction extends ActionStrategy {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {
            Widget w = ((ContextMenuItem)e.getSource()).getWidget();
            WidgetPanel c = w.getPanel();
            c.removeSelection();
            WidgetModifier wm = w.getRotateModifier();
            c.add( wm );
            ControlStrategy cs = wm.getControl();
            wm.addMouseListener( cs );
            wm.addMouseMotionListener( cs );
            c.setSelection( wm );
            c.repaint();
        }

    }
}

