package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.*;

public class CreateDocumentAction extends FileAction {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ToolBarButton ) {
            ToolBarButton b = (ToolBarButton)e.getSource();
            View v = b.getView();
            if ( CPTools.hasChanged( v ) ) {
                int o = JOptionPane.showConfirmDialog( null,
                            LT( "The current document has changed, "
                                +"do you want to discard these changes?" ),
                            LT( "Document changed" ),
                            JOptionPane.YES_NO_OPTION,
                            JOptionPane.WARNING_MESSAGE );
                if ( o!=JOptionPane.YES_OPTION )
                    return;
            }
            v.getDocument().clear();
            CPTools.clearUndoLists( v );
            Application.getApplication().setTitle( null );
        }
    }
}
