package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import java.io.File;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;


public class SaveDocumentAction extends FileAction {
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ToolBarButton ) {
            ToolBarButton b = (ToolBarButton)e.getSource();
            View v = b.getView();
            File f = getOutputFile( LT( "JPAKMA Projects (*.pap)|pap" ) );
            if ( f!=null ) {
                v.execute( new SaveDocumentCommand( v.getDocument(), f.getPath() ) );
                Application.getApplication().setTitle( f.getName() );
            }
        }
    }
}

