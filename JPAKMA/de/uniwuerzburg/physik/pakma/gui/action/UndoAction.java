package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;


public class UndoAction extends ActionStrategy {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ToolBarButton ) {
            ToolBarButton b = (ToolBarButton)e.getSource();
            View v = b.getView().getCurrentView();
            v.undoOperation();
        }
    }
}

