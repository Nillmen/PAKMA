package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.*;
import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.model.WidgetModel;


public class SetPMWidgetSizeAction extends ActionStrategy {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {
            ContextMenuItem mi = (ContextMenuItem)e.getSource();
            Widget w = mi.getWidget();
            WidgetModel m = w.getModel();
            View v = w.getView();
            int idx;
            if ( mi.getArgument() instanceof Integer )
                idx = ((Integer)mi.getArgument()).intValue();
            else
                idx = 0;
            Dimension size = w.getPreferredSize( idx );
            Rectangle r = w.getBounds();
            Point center = new Point( (int)(r.getX()+r.getWidth()/2),
                                      (int)(r.getY()+r.getHeight()/2)
                                      );
            r = new Rectangle( (int)(center.getX()-size.getWidth()/2),
                               (int)(center.getY()-size.getHeight()/2),
                               (int)size.getWidth(),
                               (int)size.getHeight() );
            v.execute( new ResizeWidgetCommand( m, r ) );
        }
    }
}





