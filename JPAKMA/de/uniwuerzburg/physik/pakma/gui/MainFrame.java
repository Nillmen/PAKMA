package de.uniwuerzburg.physik.pakma.gui;

import java.awt.*;
import java.awt.event.*;
import java.awt.geom.*;
import java.util.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;

public class MainFrame extends JFrame implements Observer {
    public final static String APP_TITLE = "JPAKMA";
    private Document doc;

    public MainFrame( View view ) {
        setDefaultCloseOperation( WindowConstants.DO_NOTHING_ON_CLOSE );
        setTitle( null );
        setDocument( view.getDocument() );
        addWindowListener( new CloseWndListener() );
        getContentPane().add( view, BorderLayout.CENTER );
        setSize( 400, 300 );
        WindowUtilities.centerWindow( this );
        setVisible( true );
        addComponentListener( new ResizeListener() );
        doc.clearModified();
    }

    public void setTitle( String title ) {
        if ( title!=null && title.length()>0 )
            super.setTitle( APP_TITLE+" - "+title );
        else
            super.setTitle( APP_TITLE );
    }

    protected synchronized void setDocument( Document doc ) {
        if ( this.doc!=null )
            this.doc.deleteObserver( this );
        this.doc = doc;
        if ( this.doc!=null )
            this.doc.addObserver( this );
    }

    public Document getDocument() {
        return doc;
    }

    public void update( Observable o, Object arg ) {
        setTitle( doc==null?null:doc.getTitle() );
    }

    protected void saveCurrentSizeToSettings() {
        if ( getDocument()==null )
            return;

        Dimension d = Application.getApplication().getFrameSize();
        Point2D p = new Point2D.Double( d.getWidth(), d.getHeight() );

        Model m = getDocument().get( SettingsModel.MODEL_SETTINGS );

        if ( m==null ) {
            m = new SettingsModel( getDocument() );
            getDocument().put( m );
        }

        Point2D p1 = ((WidgetModel)m).getPoint(
                                  SettingsModel.ATTR_FRAME_SIZE,
                                  null );
        if ( p1==null || p1.getX()!=p.getX() || p1.getY()!=p.getY() )
            m.put( SettingsModel.ATTR_FRAME_SIZE, p );
    }

    protected class ResizeListener implements ComponentListener {
        public void componentHidden( ComponentEvent e ) {
        }

        public void componentMoved( ComponentEvent e ) {
        }

        public void componentResized( ComponentEvent e ) {
            MainFrame f = (MainFrame)e.getSource();
            f.saveCurrentSizeToSettings();
        }

        public void componentShown( ComponentEvent e ) {
        }
    }
    
    protected class CloseWndListener extends WindowAdapter {
        public void windowClosing( WindowEvent e ) {
            ExitAction ea = new ExitAction();
            ea.actionPerformed( null );
        }
    }    
}
