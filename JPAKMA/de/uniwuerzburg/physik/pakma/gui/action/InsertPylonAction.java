package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.*;
import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.model.WidgetModel;


public class InsertPylonAction extends ActionStrategy {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {
            ContextMenuItem mi = (ContextMenuItem)e.getSource();
            ContextMenu cm = mi.getContextMenu();
            Widget w = mi.getWidget();
            WidgetModel m = w.getModel();
            View v = w.getView();

            if ( cm.getInvoker() instanceof ConnectionLineWidget ) {
                ConnectionLineWidget lw =
                    (ConnectionLineWidget)cm.getInvoker();
                int iFrom = ConnectionWidget.getViaIndex( lw.getFromKey() );
                int iTo = ConnectionWidget.getViaIndex( lw.getToKey() );
                int idx;

                if ( iFrom<0 && iTo<0 )
                    idx = 0;
                else if ( iTo<0 )
                    idx = iFrom+1;
                else
                    idx = iTo;
                Point pos = cm.getOrigin();
                String via = ConnectionWidget.makeViaKey( idx );
                pos.translate( w.getX(), w.getY() );
                v.execute( new InsertPylonCommand( m, via, pos ) );
            }
        }
    }
}



