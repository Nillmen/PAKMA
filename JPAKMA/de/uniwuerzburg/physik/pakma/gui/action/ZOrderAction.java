package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


public class ZOrderAction extends ActionStrategy {
    public final static int MOVE_TO_FRONT = 0;
    public final static int MOVE_TO_BACK = 1;
    private int mode = MOVE_TO_FRONT;

    public ZOrderAction( int mode ) {
        this.mode = mode;
    }

    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ContextMenuItem ) {
            Widget w = ((ContextMenuItem)e.getSource()).getWidget();
            if ( w!=null ) {
                // es gibt kein Command, mit dem sich die Z-Order ver�ndern
                // l��t (was aber durchaus realisierbar w�re), daher
                // greifen wir hier direkt auf die Widget-Methode zu
                if ( mode==MOVE_TO_FRONT )
                    w.moveToFront();
                else
                    w.moveToBack();
            }
        }
    }
}

