package de.uniwuerzburg.physik.pakma.gui;

import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;


public class InspectorFrame extends JFrame {
    public final static String FRAME_TITLE = "Document Inspector";

    protected View view;

    public InspectorFrame( Document doc ) {
        setTitle( LocalizedStrings.get( FRAME_TITLE ) );
        view = new InspectorView( doc );
        getContentPane().setLayout( new BorderLayout() );
        getContentPane().add( view, BorderLayout.CENTER );
        setSize( 400, 200 );
        setLocation( 0, 0 );
        setVisible( true );
        addWindowListener( new ExitListener() );
    }

    public void setDocument( Document doc ) {
        view.setDocument( doc );
    }

    protected class ExitListener extends WindowAdapter {
        public void windowClosing( WindowEvent event ) {
            view.setDocument( null );
        }
    }
}
