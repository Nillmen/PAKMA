package de.uniwuerzburg.physik.pakma.gui;

import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;


public class WidgetControlFrame extends JFrame {
    public final static String FRAME_TITLE = "Object Control Center";
    private View wcv;

    public WidgetControlFrame( View view ) {
        setTitle( LocalizedStrings.get( FRAME_TITLE ) );
        wcv = new WidgetControlView( view );
        getContentPane().setLayout( new BorderLayout() );
        getContentPane().add( wcv, BorderLayout.CENTER );
        setSize( 400, 200 );
        Dimension screen = Toolkit.getDefaultToolkit().getScreenSize();
        setLocation( (int)(screen.getWidth()-getWidth())/2,
                     (int)(screen.getHeight()-getHeight())/2 );
        setVisible( true );
        addWindowListener( new ExitListener() );
    }

    public void setDocument( Document doc ) {
        wcv.setDocument( doc );
    }

    protected class ExitListener extends WindowAdapter {
        public void windowClosing( WindowEvent event ) {
            wcv.setDocument( null );
        }
    }
}
