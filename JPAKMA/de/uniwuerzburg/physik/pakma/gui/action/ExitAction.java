package de.uniwuerzburg.physik.pakma.gui.action;

import java.io.*;
import java.awt.event.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;


public class ExitAction extends FileAction {
    public void actionPerformed( ActionEvent e ) {
        Document doc = Application.getApplication().getDocument();
        if ( doc!=null && doc.isModified() ) {
            int o = JOptionPane.showConfirmDialog( null,
                                                   LT( "Do you want to save the changes before quit?" ),
                                                   LT( "Document changed" ),
                                                   JOptionPane.YES_NO_CANCEL_OPTION,
                                                   JOptionPane.WARNING_MESSAGE );
            if ( o==JOptionPane.CANCEL_OPTION )
                return;
            if ( o==JOptionPane.YES_OPTION ) {
                File f = getOutputFile( LT( "JPAKMA Projects (*.pap)|pap" ) );
                if ( f!=null ) {
                    Command c = new SaveDocumentCommand( doc, f.getPath() );
                    c.execute( null );
                }
            }
        }
        System.exit( 0 );
    }
}

